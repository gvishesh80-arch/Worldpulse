import {firebaseConfig,newsletterUrl} from './account-config.js';
const $=s=>document.querySelector(s);
const status=$('#account-status');
const promptAllowed=key=>{try{return !sessionStorage.getItem('wp-prompt-'+key)}catch{return false}};
const markPrompt=key=>{try{sessionStorage.setItem('wp-prompt-'+key,'1')}catch{}};
const eligible=!/(login|subscribe|privacy|notifications)\.html$/.test(location.pathname);
function makePrompt(id,heading,description,action){const el=document.createElement('aside');el.id=id;el.className='wp-visitor-prompt';el.hidden=true;el.setAttribute('aria-label',heading);const close=document.createElement('button');close.type='button';close.className='wp-prompt-close';close.textContent='×';close.setAttribute('aria-label','Dismiss '+heading);close.onclick=()=>{el.hidden=true};const h=document.createElement('h2');h.textContent=heading;const p=document.createElement('p');p.textContent=description;el.append(close,h,p,action);document.body.append(el);return el;}
if(eligible && firebaseConfig.apiKey && firebaseConfig.authDomain && firebaseConfig.projectId && firebaseConfig.appId){const b=document.createElement('button');b.type='button';b.dataset.googleContinue='';b.textContent='Continue with Google';const el=makePrompt('wp-google-prompt','Welcome to WorldPulse','Sign in with your Google account. Free and optional.',b);const status=document.createElement('p');status.setAttribute('role','status');el.append(status);}
if(eligible && promptAllowed('newsletter')){let configured=false;try{configured=new URL(newsletterUrl).protocol==='https:'}catch{}if(configured){const a=document.createElement('a');a.textContent='Subscribe for free';a.href=new URL('../subscribe.html',import.meta.url).href;const el=makePrompt('wp-newsletter-prompt','Stay informed. For free.','Get WorldPulse news in your inbox. No payment required. Unsubscribe anytime.',a);setTimeout(()=>{el.hidden=false;markPrompt('newsletter')},10000);}}

const say=s=>{if(status)status.textContent=s};
const link=$('#newsletter-link');
if(link){try{const u=new URL(newsletterUrl);if(u.protocol==='https:'){link.href=u.href;link.hidden=false;$('#newsletter-status').textContent='Open our secure newsletter signup form.'}}catch{}}
if(firebaseConfig.apiKey && firebaseConfig.authDomain && firebaseConfig.projectId && firebaseConfig.appId){
try{
const {initializeApp}=await import('https://www.gstatic.com/firebasejs/11.10.0/firebase-app.js');
const {getAuth,onAuthStateChanged,GoogleAuthProvider,signInWithPopup,signInWithEmailAndPassword,createUserWithEmailAndPassword,sendPasswordResetEmail,sendEmailVerification,signOut}=await import('https://www.gstatic.com/firebasejs/11.10.0/firebase-auth.js');
const auth=getAuth(initializeApp(firebaseConfig));
const form=$('#login-form');
const googlePrompt=document.querySelector('#wp-google-prompt');
if(googlePrompt){googlePrompt.querySelector('[data-google-continue]').onclick=async()=>{try{const provider=new GoogleAuthProvider();provider.setCustomParameters({prompt:'select_account'});await signInWithPopup(auth,provider);googlePrompt.hidden=true;}catch{googlePrompt.querySelector('[role=status]').textContent='Sign-in was not completed. Please try again.';}};}

const run=fn=>async()=>{try{await fn()}catch(e){say(({ 'auth/invalid-credential':'Invalid email or password.', 'auth/weak-password':'Choose a stronger password.', 'auth/email-already-in-use':'Unable to register. Try signing in or resetting your password.', 'auth/popup-closed-by-user':'Sign-in window closed.'})[e.code]||'Request could not be completed. Please try again.')}};
onAuthStateChanged(auth,user=>{document.querySelectorAll('[data-account-link]').forEach(a=>a.textContent=user?'My account':'Sign in');if(googlePrompt){googlePrompt.hidden=!!user || !promptAllowed('google');if(!googlePrompt.hidden)markPrompt('google');}if(form)form.hidden=!!user;if($('#account-panel'))$('#account-panel').hidden=!user;if(user){if($('#account-email'))$('#account-email').textContent=user.email||'';say(user.emailVerified?'Signed in.':'Signed in. Please verify your email.');}else say('Sign in or create your free account.');});
if(form){form.addEventListener('submit',e=>{e.preventDefault();run(async()=>{await signInWithEmailAndPassword(auth,$('#email').value,$('#password').value)})()});$('#register').onclick=run(async()=>{if(!form.reportValidity())return;const result=await createUserWithEmailAndPassword(auth,$('#email').value,$('#password').value);await sendEmailVerification(result.user);say('Account created. Check your email for verification.')});$('#google-login').onclick=run(()=>signInWithPopup(auth,new GoogleAuthProvider()));$('#reset').onclick=run(async()=>{if(!$('#email').reportValidity())return;await sendPasswordResetEmail(auth,$('#email').value);say('If the account exists, check your email for reset instructions.')});$('#logout').onclick=run(()=>signOut(auth));$('#verify').onclick=run(async()=>{if(auth.currentUser){await sendEmailVerification(auth.currentUser);say('Verification email requested.')}});}
}catch{say('Sign-in service unavailable. Please try again later.');}
}else say('Account registration is not yet activated. News remains freely available.');
