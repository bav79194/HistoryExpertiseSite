(() => {
    const message=document.getElementById('profileMessage');
    function node(tag,text,className){const el=document.createElement(tag);el.textContent=text;if(className)el.className=className;return el;}
    document.getElementById('logoutButton').addEventListener('click',()=>{localStorage.removeItem('access');localStorage.removeItem('refresh');location.href='/';});
    async function load(){
        try{
            const data=await Site.request('/api/applications/',{auth:true});
            const list=data.results || data;
            message.textContent=list.length?'':'У вас пока нет заявок. Рассчитайте стоимость и отправьте первую заявку.';
            const container=document.getElementById('applications');container.replaceChildren();
            list.forEach(item=>{
                const card=node('article','','application-card');
                const top=node('div','','application-top');
                top.append(node('h3','Заявка №'+item.id),node('span',item.status_label,'status '+item.status));
                card.append(top,node('p',item.area_name+' · '+item.work_type_name+' · '+item.area_type_name),node('p','Площадь: '+item.area_size+' '+(item.size_unit==='ha'?'га':'м²')));
                if(item.estimated_min!==null && item.estimated_max!==null)card.append(node('p','Стоимость: '+Site.money(item.estimated_min)+' — '+Site.money(item.estimated_max)));
                card.append(node('p','Подана: '+new Date(item.created_at).toLocaleString('ru-RU')));
                card.append(node('div',item.admin_comment || 'Заявка ожидает ответа администратора.','admin-comment'));
                container.append(card);
            });
        }catch(error){if(error.status===401){location.href='/login/?next=/profile/';return;}message.textContent=error.message;}
    }
    load();
})();
