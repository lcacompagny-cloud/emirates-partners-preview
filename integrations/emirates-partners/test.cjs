const fs=require('fs'), vm=require('vm'), assert=require('assert'), crypto=require('crypto');
function setup(opts={}) {
 const props=new Map(), cache=new Map(), sent=[];
 let locked=false;
 const ctx=vm.createContext({console,MailApp:{getRemainingDailyQuota:()=>opts.quota??100,sendEmail(m){if(opts.failAt===sent.length+1)throw Error('send');sent.push(m)}},HtmlService:{createHtmlOutput(s){return {html:s,setTitle(){return this}}}},ContentService:{createTextOutput(s){return {text:s,setMimeType(){return this}}},MimeType:{TEXT:'text'}},Utilities:{formatDate:()=> '20261222',getUuid:()=>crypto.randomUUID(),computeDigest:(_,s)=>crypto.createHash('sha256').update(s).digest(),base64EncodeWebSafe:b=>Buffer.from(b).toString('base64url'),DigestAlgorithm:{SHA_256:'sha256'}},LockService:{getScriptLock:()=>({tryLock(){locked=true;return true},hasLock:()=>locked,releaseLock(){locked=false}})},PropertiesService:{getScriptProperties:()=>({getProperty:k=>props.get(k),setProperties:o=>Object.entries(o).forEach(([k,v])=>props.set(k,v))})},CacheService:{getScriptCache:()=>({get:k=>cache.get(k),put:(k,v)=>cache.set(k,v)})}});
 vm.runInContext(fs.readFileSync(require('path').join(__dirname,'Code.gs'),'utf8'),ctx);
 return {ctx,sent};
}
function request(override={}) {const p={nom:'Test',email:'test@example.com',telephone:'+971 50 000 0000',pays:'France',confidentialite:'on',website:'',...override};return {parameter:p,parameters:{...p,services:['visa-residence','emirates-id']},postData:{length:500}}}
let a=setup();assert.match(a.ctx.doGet().text,/disponible/);assert.match(a.ctx.doPost(request()).html,/Merci pour votre demande/);assert.equal(a.sent.length,2);assert.equal(a.sent[0].to,'emirates.partners1@gmail.com');assert.equal(a.sent[1].to,'test@example.com');assert.match(a.sent[0].body,/Visa de résidence, Emirates ID/);assert.match(a.ctx.doPost(request()).html,/indisponible/);assert.equal(a.sent.length,2);
for(const o of [{email:'a@x.com,b@y.com'},{nom:''},{website:'spam'},{confidentialite:''},{precisions:'a'.repeat(2001)}]){let x=setup();assert.match(x.ctx.doPost(request(o)).html,/vérifier/);assert.equal(x.sent.length,0)}
let x=setup();let v=request();v.parameters.services=['hack'];assert.match(x.ctx.doPost(v).html,/vérifier/);assert.equal(x.sent.length,0);
x=setup({quota:1});assert.match(x.ctx.doPost(request()).html,/indisponible/);assert.equal(x.sent.length,0);
x=setup({failAt:1});assert.match(x.ctx.doPost(request()).html,/indisponible/);assert.equal(x.sent.length,0);
x=setup({failAt:2});assert.match(x.ctx.doPost(request()).html,/Demande reçue/);assert.equal(x.sent.length,1);
x=setup();for(let i=0;i<4;i++)assert.match(x.ctx.doPost(request({email:'test'+i+'@example.com'})).html,/Merci/);assert.match(x.ctx.doPost(request({email:'test5@example.com'})).html,/indisponible/);assert.equal(x.sent.length,8);
console.log('PASS — 12 scénarios : GET, réception, confirmation, doublon, validation, honeypot, services, quota, erreurs partielles, limitation minute. Aucun mail réel.');

