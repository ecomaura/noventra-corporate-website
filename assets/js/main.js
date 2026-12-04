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
