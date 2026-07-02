document.addEventListener('DOMContentLoaded', async () => {
    const appContainer = document.getElementById('app-container');

    try {
        const res = await fetch('data.json');
        const data = await res.json();
        
        if (data.length === 0) return;

        // Filter out folders with no images
        const validData = data.filter(item => item.images.length > 0);

        validData.forEach((item) => {
            const col = document.createElement('div');
            col.className = 'cluster-col';
            
            const numImgs = item.images.length;
            
            // Weight the column width based on the square root of image count 
            // This prevents a folder with 20 images from taking 10x the width of a folder with 2 images
            col.style.flex = Math.max(1, Math.sqrt(numImgs)); 
            
            const title = document.createElement('div');
            title.className = 'cluster-title';
            title.textContent = item.period;
            col.appendChild(title);

            const grid = document.createElement('div');
            grid.className = 'cluster-grid';
            
            // Math to find the most square-like grid that fits all images
            let cols = Math.ceil(Math.sqrt(numImgs));
            let rows = Math.ceil(numImgs / cols);
            
            grid.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
            grid.style.gridTemplateRows = `repeat(${rows}, 1fr)`;
            
            item.images.forEach((imgSrc) => {
                const imgWrap = document.createElement('div');
                imgWrap.className = 'img-wrapper';
                
                const baseImg = document.createElement('img');
                baseImg.className = 'base-img';
                baseImg.src = `${imgSrc}`;
                baseImg.loading = 'lazy';
                
                const fullImg = document.createElement('img');
                fullImg.className = 'full-img';
                fullImg.src = `${imgSrc}`;
                fullImg.loading = 'lazy';
                
                imgWrap.appendChild(baseImg);
                imgWrap.appendChild(fullImg);
                grid.appendChild(imgWrap);
            });
            
            col.appendChild(grid);
            appContainer.appendChild(col);
        });

    } catch (err) {
        console.error("Error loading data:", err);
    }
});
