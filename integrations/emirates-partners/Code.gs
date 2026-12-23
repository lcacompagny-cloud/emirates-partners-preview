// Emirates Partners — réception des demandes (Google Apps Script).
// Créer un NOUVEAU projet Apps Script. Ne pas toucher au questionnaire client.
const EP_RECIPIENT = 'emirates.partners1@gmail.com';
const EP_WHATSAPP = 'https://wa.me/971558928572';
const EP_DAILY_LIMIT = 30;
const EP_PER_MINUTE_LIMIT = 4;
const EP_SERVICES = {
  'creation-societe': 'Création de société',
  'visa-residence': 'Visa de résidence',
  'emirates-id': 'Emirates ID',
  'visa-familial': 'Visa familial',
  'assistance-bancaire': 'Assistance bancaire',
  'expatriation': 'Expatriation',
  'autre': 'Autre'
};

function autoriserEmiratesPartners() {
  console.log('Autorisation MailApp OK. Quota restant : ' + MailApp.getRemainingDailyQuota());
}
function doGet() {
  return ContentService.createTextOutput('Emirates Partners — service de contact disponible.').setMimeType(ContentService.MimeType.TEXT);
}
function epPage_(title, message) {
  // title et message sont des constantes internes, jamais des valeurs du formulaire.
  return HtmlService.createHtmlOutput('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+title+'</title><style>body{font:16px system-ui,sans-serif;background:#f6f3ec;color:#162837;margin:0;padding:32px}main{max-width:560px;margin:9vh auto;background:white;border:1px solid #e1d8cb;padding:32px;border-radius:12px}h1{font:700 29px Georgia,serif}p{line-height:1.6}a{color:#176a52}strong{color:#9a7436}</style></head><body><main><strong>EMIRATES PARTNERS</strong><h1>'+title+'</h1><p>'+message+'</p><p><a href="'+EP_WHATSAPP+'" target="_blank" rel="noopener noreferrer">Nous contacter sur WhatsApp</a> · <a href="mailto:'+EP_RECIPIENT+'">'+EP_RECIPIENT+'</a></p><p>Vous pouvez revenir au site avec le bouton Précédent du navigateur.</p></main></body></html>').setTitle(title);
}
function doPost(e) {
  const invalid = () => epPage_('Demande à vérifier', 'Votre demande n’a pas été envoyée. Revenez au formulaire et vérifiez les champs obligatoires, ou contactez-nous directement.');
  const unavailable = () => epPage_('Envoi temporairement indisponible', 'Nous ne pouvons pas confirmer la réception de votre demande. Contactez-nous par WhatsApp ou par e-mail.');
  if (!e || !e.parameter || !e.parameters || !e.postData || e.postData.length > 16000) return invalid();
  const p = e.parameter;
  if (String(p.website || '').trim() || p.confidentialite !== 'on') return invalid();
  const val = (k, max) => {
    const v = String(p[k] || '').trim();
    if (v.length > max || /[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/.test(v)) throw new Error('invalid');
    return v;
  };
  let d, services;
  try {
    d = {nom:val('nom',120), email:val('email',254), telephone:val('telephone',50), pays:val('pays',100), activite:val('activite',160), personnes:val('personnes',30), calendrier:val('calendrier',60), precisions:val('precisions',2000)};
    services = [...new Set(e.parameters.services || [])];
    if (!d.nom || !d.pays || !/^[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]+$/.test(d.email) || !/^[+0-9 ()\-.]{5,50}$/.test(d.telephone) || !services.length || services.length > 7 || services.some(k => !Object.prototype.hasOwnProperty.call(EP_SERVICES,k))) return invalid();
  } catch (_) { return invalid(); }
  const now = Date.now(), day = Utilities.formatDate(new Date(now),'UTC','yyyyMMdd'), minute = Math.floor(now/60000);
  const hash = Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,d.email.toLowerCase())).slice(0,43);
  const lock = LockService.getScriptLock();
  let ref;
  try {
    if (!lock.tryLock(5000)) return unavailable();
    const props = PropertiesService.getScriptProperties();
    const cache = CacheService.getScriptCache();
    const date = props.getProperty('ep_day'), min = props.getProperty('ep_minute');
    const daily = date === day ? Number(props.getProperty('ep_daily') || 0) : 0;
    const burst = min === String(minute) ? Number(props.getProperty('ep_burst') || 0) : 0;
    if (daily >= EP_DAILY_LIMIT || burst >= EP_PER_MINUTE_LIMIT || cache.get('ep_'+hash) || MailApp.getRemainingDailyQuota() < 2) return unavailable();
    // Réserver avant l'envoi : même en cas d'erreur, limite anti-abus maintenue.
    props.setProperties({ep_day:day,ep_daily:String(daily+1),ep_minute:String(minute),ep_burst:String(burst+1)});
    cache.put('ep_'+hash,'1',600);
    ref = 'EP-' + Utilities.getUuid().slice(0,8).toUpperCase();
  } catch (_) { return unavailable(); }
  finally { if (lock.hasLock()) lock.releaseLock(); }
  const body = ['Référence : '+ref,'Nom : '+d.nom,'E-mail : '+d.email,'Téléphone : '+d.telephone,'Pays : '+d.pays,'Prestations : '+services.map(k=>EP_SERVICES[k]).join(', '),'Activité : '+d.activite,'Personnes : '+d.personnes,'Calendrier : '+d.calendrier,'Précisions : '+d.precisions,'Information confidentialité acceptée : oui'].join('\n');
  try {
    MailApp.sendEmail({to:EP_RECIPIENT,subject:'Emirates Partners — nouvelle demande '+ref,body:body,name:'Emirates Partners — formulaire',replyTo:d.email});
  } catch (_) { return unavailable(); }
  // La notification client a réussi ; ne pas inviter à renvoyer si seul l'accusé échoue.
  try {
    MailApp.sendEmail({to:d.email,subject:'Emirates Partners — demande reçue '+ref,body:'Bonjour,\n\nMerci pour votre demande. Emirates Partners a reçu votre message et reviendra vers vous. Votre référence est '+ref+'.\n\nPremier échange gratuit.\nEmirates Partners\n'+EP_RECIPIENT+'\nWhatsApp : +971 55 8928 572',name:'Emirates Partners',replyTo:EP_RECIPIENT});
  } catch (_) {
    return epPage_('Demande reçue','Votre demande a été transmise à Emirates Partners. L’e-mail de confirmation n’a pas pu être envoyé. Nous reviendrons vers vous.');
  }
  return epPage_('Merci pour votre demande','Votre demande a été transmise à Emirates Partners. Un e-mail de confirmation vous a été envoyé.');
}

