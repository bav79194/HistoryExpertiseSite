(() => {
    const form=document.getElementById('loginForm') || document.getElementById('registerForm');
    const register=form.id==='registerForm';
    const message=document.getElementById('authMessage');
    const button=form.querySelector('button[type="submit"]');
    let busy=false;
    document.querySelectorAll('a[href="/login/"],a[href="/register/"]').forEach(link=>{link.href=link.getAttribute('href')+'?next='+encodeURIComponent(Site.nextPath());});
    form.addEventListener('submit',async event=>{
        event.preventDefault();if(busy)return;
        message.textContent='';
        if(register && document.getElementById('password').value!==document.getElementById('password_confirm').value){message.textContent='Пароли не совпадают.';return;}
        const fields=register?['last_name','first_name','phone','password']:['phone','password'];
        const data=Object.fromEntries(fields.map(id=>[id,document.getElementById(id).value]));
        busy=true;button.disabled=true;
        try {
            if(register){
                await Site.request('/api/auth/register/',{method:'POST',data});
                location.href='/login/?next='+encodeURIComponent(Site.nextPath());
            } else {
                const result=await Site.request('/api/auth/login/',{method:'POST',data});
                localStorage.setItem('access',result.access);localStorage.setItem('refresh',result.refresh);
                location.href=Site.nextPath();
            }
        } catch(error){message.textContent=error.message;}
        finally{busy=false;button.disabled=false;}
    });
})();
