/* ZAIN ARENA push notifications service worker (root scope) */
self.addEventListener('push',function(e){
  var d={};
  try{d=e.data?e.data.json():{}}catch(x){try{d={title:e.data.text()}}catch(y){}}
  var title=d.title||'ZAIN ARENA';
  var body=d.body||'خبر جديد على زين أرينا';
  var url=d.url||'https://zainarena.site/#news';
  e.waitUntil(self.registration.showNotification(title,{
    body:body,icon:'/assets/logo.png',badge:'/assets/logo.png',dir:'rtl',lang:'ar',
    data:{url:url},tag:d.tag||'za-news'
  }));
});
self.addEventListener('notificationclick',function(e){
  e.notification.close();
  var url=(e.notification.data&&e.notification.data.url)||'https://zainarena.site/#news';
  e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(function(list){
    for(var i=0;i<list.length;i++){if(list[i].url.indexOf('zainarena')>-1&&'focus' in list[i]){list[i].navigate(url);return list[i].focus();}}
    return clients.openWindow(url);
  }));
});
