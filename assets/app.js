'use strict';
const root=document.documentElement;
try { const saved=localStorage.getItem('wp-theme'); if(saved==='dark'||saved==='light')root.dataset.theme=saved; } catch (_) {}
document.querySelector('#theme')?.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('wp-theme',root.dataset.theme);}catch(_){}});
const search=document.querySelector('#search'), category=document.querySelector('#category');
function filter(){let n=0;document.querySelectorAll('#stories article').forEach(a=>{a.hidden=!(a.textContent.toLowerCase().includes(search.value.trim().toLowerCase())&&(!category.value||a.dataset.category===category.value));if(!a.hidden)n++;});document.querySelector('#count').textContent=`${n} stories shown`;document.querySelector('#empty').hidden=n!==0;}
if(search&&category){search.addEventListener('input',filter);category.addEventListener('change',filter);filter();}
document.querySelectorAll('.share').forEach(b=>b.addEventListener('click',async()=>{try{if(navigator.share){await navigator.share({url:b.dataset.url});}else{await navigator.clipboard.writeText(b.dataset.url);b.textContent='Copied';}}catch(_){b.textContent='Use original link';}}));
