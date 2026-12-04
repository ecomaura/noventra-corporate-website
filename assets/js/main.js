/* Noventra – shared behaviour. Edit the number below (country code + number, digits only). */
var WA_NUMBER = "919999999999";
function waLink(text){return "https://wa.me/"+WA_NUMBER+"?text="+encodeURIComponent(text||"Hello Noventra, I would like to discuss a requirement.");}
document.addEventListener("DOMContentLoaded",function(){
  var nav=document.getElementById("nav"),btn=document.getElementById("menu-btn");
  if(btn){btn.addEventListener("click",function(){var o=nav.classList.toggle("open");btn.setAttribute("aria-expanded",o);});}
  document.querySelectorAll("[data-wa]").forEach(function(a){a.href=waLink(a.getAttribute("data-wa"));a.target="_blank";a.rel="noopener";});
  document.querySelectorAll(".yr").forEach(function(e){e.textContent=new Date().getFullYear();});
  var f=document.getElementById("enquiry-form");
  if(f){f.addEventListener("submit",function(e){e.preventDefault();
    var d=new FormData(f);
    var msg="Hello Noventra,\nName: "+d.get("name")+"\nEmail: "+d.get("email")+"\nPhone: "+d.get("phone")+"\nArea: "+d.get("area")+"\nRequirement: "+(d.get("message")||"-");
    window.open(waLink(msg),"_blank","noopener");
    document.getElementById("form-note").textContent="Opening WhatsApp with your enquiry. Press send there to complete it.";
  });}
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
