// Prime the complete loop, including off-screen photos, before it starts moving.
function primeCarousels() {
document.querySelectorAll('.gallery-strip,.about-marquee,.training-scroll-inner').forEach(strip => {
  const images = [...strip.querySelectorAll('img')];
  if (!images.length) return;
  strip.setAttribute('data-carousel-loading', '');
  // Images are lazy in the markup so they don't compete with the hero photo; fetch them once the page has loaded.
  images.forEach(img => { img.loading = 'eager'; });
  Promise.all(images.map(img => {
    if (typeof img.decode === 'function') return img.decode().catch(() => {});
    if (img.complete) return Promise.resolve();
    return new Promise(resolve => {
      img.addEventListener('load', resolve, { once: true });
      img.addEventListener('error', resolve, { once: true });
    });
  })).then(() => strip.removeAttribute('data-carousel-loading'));
});
}
if (document.readyState === 'complete') primeCarousels(); else window.addEventListener('load', primeCarousels, { once: true });
