function visuMenu(menu) {
    const menuContainer = document.getElementById('visu-menu');
    const visu = document.getElementById('visu-frame');
    let selectedButton;
    let ready = false;

    menu.forEach(item => {
        const button = document.createElement('a');
        const text = document.createTextNode(item.title);
        button.appendChild(text);
        button.href = 'javascript:void(0)';
        button.setAttribute('title', item.description);
        button.dataset.file = item.file;
        button.classList.add('visu-menu-item', 'md-button');
        button.addEventListener('click', (e) => {
            e.preventDefault();
            selectedButton = button;
            if (ready) loadData(item.file, e);
        });
        if (!selectedButton) selectedButton = button;
        menuContainer.appendChild(button);
    });

    window.addEventListener('message', (e) => {
        if (e.origin === window.location.origin && e.source === visu.contentWindow &&
            e.data?.type === 'khiops-visu-ready' && !ready) {
            ready = true;
            selectedButton?.click();
        }
    });
    visu.contentWindow.postMessage({ type: 'khiops-visu-init' }, window.location.origin);
}

function updateMenuActive(button) {
    let buttons = document.getElementsByClassName('visu-menu-item');

    Array.from(buttons).forEach(b => {
        b.classList.remove('is-active');
        b.classList.remove('md-button--primary');
    });

    button.classList.add('is-active');
    button.classList.add('md-button--primary');
}

async function loadData(file, e) {
    const visu = document.getElementById('visu-frame');
    
    fetch(file).then((response) => {
        response.json().then((data) => {
            if (visu && visu.contentWindow) {
                updateMenuActive(e.target);
                visu.contentWindow.postMessage(data, window.location.origin);
            }
        })
    });
}
