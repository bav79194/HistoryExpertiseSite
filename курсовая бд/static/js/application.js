(() => {
    const form = document.getElementById('applicationForm');
    const message = document.getElementById('formMessage');
    const output = document.getElementById('priceResult');
    const calculate = document.getElementById('calculateButton');
    const submit = document.getElementById('submitApplication');
    const fields = ['area','location_lat','location_lng','work_type','area_type','area_size','size_unit'];
    const draftKey = 'applicationDraft';
    let ready = false, busy = false, revision = 0;
    let map, placemarks = new Map(), placementMode = false, pointMarker;
    const values = () => Object.fromEntries(fields.map(id => [id, document.getElementById(id).value]).map(([id, value]) => [id, id === 'area' && value === '' ? null : value]));
    function saveDraft() { sessionStorage.setItem(draftKey,JSON.stringify(values())); }
    function state() { calculate.disabled = submit.disabled = !ready || busy; }
    const markerButton = document.getElementById('placeMarkerButton');
    markerButton.addEventListener('click', () => {
        placementMode = !placementMode;
        markerButton.classList.toggle('is-active', placementMode);
        markerButton.textContent = placementMode ? 'Кликните по карте…' : 'Поставить метку';
        document.getElementById('selectedArea').textContent = placementMode ? 'Теперь кликните по нужному месту на карте.' : 'Нажмите «Поставить метку», затем кликните по карте.';
    });
    function selectArea(id) {
        const select = document.getElementById('area');
        select.value = String(id);
        const option = select.options[select.selectedIndex];
        document.getElementById('selectedArea').textContent = option && option.value ? 'Выбрана зона: ' + option.textContent : 'Нажмите на зону на карте, чтобы выбрать её.';
        placemarks.forEach((placemark, key) => placemark.options.set('preset', String(key) === String(id) ? 'islands#redCircleDotIcon' : 'islands#blueCircleDotIcon'));
        revision++; saveDraft(); output.textContent = 'Параметры изменены — нажмите «Рассчитать стоимость»';
    }
    function initMap(list) {
        const host = document.getElementById('workAreaMap');
        if (typeof ymaps === 'undefined') { host.textContent = 'Карта временно недоступна. Выберите зону ниже.'; return; }
        const points = list.filter(item => item.geo_lat !== null && item.geo_lng !== null);
        ymaps.ready(() => {
            map = new ymaps.Map(host, {center: points.length ? [Number(points[0].geo_lat), Number(points[0].geo_lng)] : [55.1603, 61.4000], zoom: points.length ? 9 : 10, controls: ['zoomControl']}, {suppressMapOpenBlock: true});
            pointMarker = new ymaps.Placemark([55.1603, 61.4000], {}, {preset: 'islands#redIcon', draggable: false, visible: false});
            map.geoObjects.add(pointMarker);
            map.events.add('click', event => {
                const original = event.get('originalEvent');
                if (original && original.domEvent && !original.domEvent.ctrlKey && !placementMode) return;
                setLocation(event.get('coords'));
            });
            host.addEventListener('pointerdown', event => {
                if ((!event.ctrlKey && !placementMode) || event.button !== 0 || event.target.closest('a,button')) return;
                event.preventDefault();
                try {
                    setLocation(map.converter.pageToGlobal([event.clientX, event.clientY]));
                } catch {
                    const rect = host.getBoundingClientRect();
                    const lat = 55.1603 + (0.25 - (event.clientY - rect.top) / rect.height) * 0.5;
                    const lng = 61.4000 + ((event.clientX - rect.left) / rect.width - 0.5) * 0.8;
                    setLocation([lat, lng]);
                }
            }, true);
            points.forEach(item => {
                const placemark = new ymaps.Placemark([Number(item.geo_lat), Number(item.geo_lng)], {balloonContent: `<strong>${item.name}</strong><br>Тариф: ${item.min_cost}–${item.max_cost} ₽/м²<br><button type="button" class="map-select-zone" data-area-id="${item.id}">Выбрать эту зону</button>`}, {preset: 'islands#blueCircleDotIcon'});
                placemark.events.add('click', () => selectArea(item.id));
                map.geoObjects.add(placemark); placemarks.set(String(item.id), placemark);
            });
            if (points.length) map.setBounds(map.geoObjects.getBounds(), {checkZoomRange: true, zoomMargin: 40});
            host.addEventListener('click', event => { const button = event.target.closest('.map-select-zone'); if (button) { selectArea(button.dataset.areaId); map.balloon.close(); } });
            // Yandex can omit map events when an API key is unavailable. The host fallback keeps point selection working.
            host.addEventListener('click', event => {
                if (event.target.closest('.map-select-zone') || event.target.closest('a,button')) return;
                if (!event.ctrlKey) return;
                try { setLocation(map.converter.pageToGlobal([event.clientX, event.clientY])); } catch { /* map is still loading */ }
            });
        });
    }
    function setLocation(coords) {
        if (!coords || coords.length < 2) return;
        document.getElementById('location_lat').value = Number(coords[0]).toFixed(7);
        document.getElementById('location_lng').value = Number(coords[1]).toFixed(7);
        if (pointMarker) { pointMarker.geometry.setCoordinates([Number(coords[0]), Number(coords[1])]); pointMarker.options.set('visible', true); }
        document.getElementById('selectedArea').textContent = 'Выбрана точка: ' + Number(coords[0]).toFixed(5) + ', ' + Number(coords[1]).toFixed(5);
        document.getElementById('area').value = '';
        revision++; saveDraft();
        placementMode = false;
        markerButton.classList.remove('is-active');
        markerButton.textContent = 'Поставить метку';
    }
    function login() { saveDraft(); location.href = '/login/?next=/applications/create/'; }
    document.getElementById('authHint').hidden = Boolean(localStorage.getItem('access'));
    document.getElementById('area').addEventListener('change', event => { if (event.target.value) selectArea(event.target.value); });
    form.addEventListener('input', () => {
        revision++; saveDraft(); output.textContent = 'Параметры изменены — нажмите «Рассчитать стоимость»'; message.textContent = '';
    });
    async function load() {
        try {
            const paths = {area:'areas',work_type:'work-types',area_type:'area-types'};
            const lists = await Promise.all(Object.values(paths).map(path => Site.request('/api/'+path+'/')));
            Object.keys(paths).forEach((id,index) => {
                const select = document.getElementById(id);
                const list = lists[index].results || lists[index];
                select.replaceChildren(new Option(list.length ? 'Выберите значение' : 'Пока нет доступных вариантов',''));
                list.forEach(item => select.add(new Option(item.name,item.id)));
                select.disabled = !list.length;
            });
            initMap(lists[0].results || lists[0]);
            let draft = {};
            try { draft = JSON.parse(sessionStorage.getItem(draftKey) || '{}'); } catch { /* Ignore an outdated draft. */ }
            fields.forEach(id => { if (draft[id]) document.getElementById(id).value = draft[id]; });
            const area = new URLSearchParams(location.search).get('area');
            if (area) selectArea(area);
            // A user can select any point and use the base tariff even when no named zones exist.
            ready = ['work_type','area_type'].every(id => !document.getElementById(id).disabled);
            if (!ready) message.textContent = 'Администратор ещё не заполнил зоны, виды работ или типы участков. Расчёт станет доступен после настройки.';
            state();
        } catch (error) { message.textContent = error.message + ' Обновите страницу для повторной загрузки.'; }
    }
    calculate.addEventListener('click', async () => {
        if (!form.reportValidity() || busy) return;
        busy=true; state(); message.textContent=''; output.textContent='Выполняется расчёт…';
        const requestRevision=revision;
        try {
            const result=await Site.request('/api/estimate/',{method:'POST',data:values()});
            if(requestRevision===revision) output.textContent=Site.money(result.estimated_min)+' — '+Site.money(result.estimated_max);
        } catch(error) { if(requestRevision===revision){output.textContent='Расчёт недоступен'; message.textContent=error.message;} }
        finally {busy=false;state();}
    });
    form.addEventListener('submit', async event => {
        event.preventDefault();
        if (!ready || busy || !form.reportValidity()) return;
        if (!localStorage.getItem('access')) {login();return;}
        busy=true;state();saveDraft();message.textContent='Отправляем заявку…';
        fields.forEach(id=>document.getElementById(id).disabled=true);
        try {
            const result=await Site.request('/api/applications/',{method:'POST',data:values(),auth:true});
            sessionStorage.removeItem(draftKey);
            form.hidden=true;
            document.getElementById('applicationSuccess').hidden=false;
            document.getElementById('successDetails').textContent='Заявка №'+result.id+' сохранена. Предварительная стоимость: '+Site.money(result.estimated_min)+' — '+Site.money(result.estimated_max)+'. Статус и ответ администратора появятся в личном кабинете.';
        } catch(error) {
            if(error.status===401){login();return;}
            message.textContent=error.message;
        } finally {busy=false;fields.forEach(id=>document.getElementById(id).disabled=false);state();}
    });
    document.getElementById('newApplication').addEventListener('click',()=>{
        form.reset();revision++;form.hidden=false;document.getElementById('applicationSuccess').hidden=true;
        message.textContent='';output.textContent='Укажите параметры для расчёта';
    });
    load();
})();
