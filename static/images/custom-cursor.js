document.addEventListener('DOMContentLoaded', () => {
    const dot = document.createElement('div');
    dot.id = 'cursor-dot';
    
    // FORCED STYLES: This ensures it sits on top of your background images
    dot.style.position = 'fixed';
    dot.style.zIndex = '99999'; 
    dot.style.pointerEvents = 'none';
    dot.style.display = 'block'; 
    
    dot.className = 'hidden md:block w-6 h-6 border-2 border-white rounded-full transition-transform duration-100 ease-out';
    
    const style = document.createElement('style');
    style.innerHTML = `
        #cursor-dot { 
            transform: translate(-50%, -50%); 
            mix-blend-mode: difference; 
            left: -100px; top: -100px;
        }
        .cursor-hover { 
            transform: translate(-50%, -50%) scale(2.5) !important; 
            background-color: rgba(255, 255, 255, 0.2); 
            border-color: transparent !important; 
        }
    `;
    
    document.head.appendChild(style);
    document.body.appendChild(dot);

    window.addEventListener('mousemove', (e) => {
        // Use requestAnimationFrame for smoother performance
        window.requestAnimationFrame(() => {
            dot.style.left = e.clientX + 'px';
            dot.style.top = e.clientY + 'px';
        });
    });

    document.addEventListener('mouseover', (e) => {
        if (e.target.closest('a, button, select, input, .group')) {
            dot.classList.add('cursor-hover');
        }
    });
    document.addEventListener('mouseout', () => {
        dot.classList.remove('cursor-hover');
    });
});