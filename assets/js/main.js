/* Noventra – shared behaviour.
   WhatsApp links are real URLs in the HTML (no JS needed). Forms post to FORM_ENDPOINT (see README). */
var WA_NUMBER = "917400219180";
var FORM_ENDPOINT = "https://formsubmit.co/ajax/info@noventracorporate.co.in";
var CONTACT_EMAIL = "info@noventracorporate.co.in";
document.addEventListener("DOMContentLoaded",function(){
  var nav=document.getElementById("nav"),btn=document.getElementById("menu-btn");
  if(btn){btn.addEventListener("click",function(){var o=nav.classList.toggle("open");btn.setAttribute("aria-expanded",o);});}
  document.querySelectorAll(".yr").forEach(function(e){e.textContent=new Date().getFullYear();});
  function esc(t){var d=document.createElement("div");d.textContent=t;return d.innerHTML;}
  document.querySelectorAll("form[data-form]").forEach(function(f){
    var note=f.querySelector(".form-note"),submit=f.querySelector("button[type=submit]");
    f.addEventListener("submit",function(e){
      e.preventDefault();
      if(!f.checkValidity()){f.reportValidity();return;}
      var d=new FormData(f);
      if(d.get("_honey")){return;}
      submit.disabled=true;note.className="form-note";note.textContent="Sending…";
      fetch(FORM_ENDPOINT,{method:"POST",headers:{"Accept":"application/json"},body:d})
        .then(function(r){return r.json().catch(function(){return {};}).then(function(j){if(!r.ok||String(j.success)==="false"){throw new Error("fail");}return j;});})
        .then(function(){
          if(window.gtag){gtag("event","generate_lead",{form_id:f.id});}
          var mail=esc(String(d.get("email")||""));
          f.innerHTML='<div class="form-ok" role="status" tabindex="-1"><svg class="ic" aria-hidden="true"><use href="#i-check"/></svg><h3>'+esc(f.getAttribute("data-ok-title"))+'</h3><p>'+esc(f.getAttribute("data-ok-text"))+(mail?' We have your email as <b>'+mail+'</b>.':'')+'</p></div>';
          var ok=f.querySelector(".form-ok");if(ok){ok.focus();}
        })
        .catch(function(){
          submit.disabled=false;note.className="form-note err";
          note.innerHTML='We could not send this just now. Please try again, or email <a href="mailto:'+CONTACT_EMAIL+'">'+CONTACT_EMAIL+'</a> or <a href="https://wa.me/'+WA_NUMBER+'?text=Hi%20Noventra%2C%20I%20would%20like%20to%20discuss%20an%20HR%20requirement." target="_blank" rel="noopener">WhatsApp us</a>.';
        });
    });
  });
});

/* ===== Motion (v1.1.0): scroll reveal, count-up, header state, hero parallax ===== */
(function(){
  var calm=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.addEventListener("DOMContentLoaded",function(){
    var hdr=document.querySelector(".site-header");
    function sc(){if(hdr)hdr.classList.toggle("scrolled",window.scrollY>12);}sc();window.addEventListener("scroll",sc,{passive:true});
    if(calm||!("IntersectionObserver" in window)){document.documentElement.classList.remove("js");return;}
    var sel=[".sec-head",".split>*",".stat",".card",".step",".cta",".form",".info",".ticks li",".eyebrow"];
    document.querySelectorAll("main section:not(.hero):not(.page-hero)").forEach(function(s){
      s.querySelectorAll(sel.join(",")).forEach(function(el){
        if(el.hasAttribute("data-rv")||el.closest("[data-rv]")&&!el.matches(".eyebrow"))return;
        var sib=Array.prototype.filter.call(el.parentNode.children,function(c){return c.matches(sel.join(","));});
        var i=Math.max(0,sib.indexOf(el));
        el.style.setProperty("--d",Math.min(i,6)*0.08+"s");
        var t=el.matches(".split>*")?(el===el.parentNode.firstElementChild?"left":"right"):(el.matches(".cta")?"zoom":"up");
        if(!el.matches(".eyebrow"))el.setAttribute("data-rv",t);
      });
    });
    var io=new IntersectionObserver(function(es){es.forEach(function(e){
      if(!e.isIntersecting)return;e.target.classList.add("in");io.unobserve(e.target);
      if(e.target.matches(".stat"))count(e.target.querySelector("b"));
    });},{threshold:.15,rootMargin:"0px 0px -6% 0px"});
    document.querySelectorAll("[data-rv],.eyebrow").forEach(function(el){io.observe(el);});
    function count(b){var m=b.textContent.match(/^(\d+)(.*)$/);if(!m||b.dataset.done)return;b.dataset.done=1;
      var end=+m[1],suf=m[2],t0=null;(function f(t){if(!t0)t0=t;var p=Math.min((t-t0)/1400,1),e=1-Math.pow(1-p,4);
        b.textContent=Math.round(end*e)+suf;if(p<1)requestAnimationFrame(f);})(performance.now());}
    var vis=document.querySelector(".hero-vis .ph");
    if(vis&&window.innerWidth>860){window.addEventListener("scroll",function(){var y=Math.min(window.scrollY,500);vis.style.transform="translateY("+(y*.08)+"px) scale(1.04)";},{passive:true});}
  });
})();
