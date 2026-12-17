(function(){
  var zones={"yes-yes":["genie","Zone de génie : je garde."],"no-yes":["excellence","Zone d'excellence : je transmets."],"yes-no":["investment","Zone d'investissement : je fais ou je collabore, selon ma réserve."],"no-no":["exhaustion","Zone d'épuisement : je me sépare."]};
  var aide=document.getElementById("matrix-help");
  function maj(){
    var e=document.querySelector('input[name="envie"]:checked'),b=document.querySelector('input[name="energie"]:checked');
    if(!e||!b)return;
    var z=zones[e.value+"-"+b.value];
    document.querySelectorAll(".matrix article").forEach(function(a){
      var on=a.dataset.zone===z[0];a.classList.toggle("selected",on);a.classList.toggle("dim",!on);
    });
    aide.textContent=z[1];
  }
  document.querySelectorAll('input[name="envie"],input[name="energie"]').forEach(function(i){i.addEventListener("change",maj)});
})();
