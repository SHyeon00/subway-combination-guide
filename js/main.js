// JS가 없으면 모든 메뉴와 일반 앵커 링크가 그대로 표시됩니다.
(() => {
  const navigation = document.querySelector('.chip-nav');
  if (!navigation) return;

  const links = Array.from(navigation.querySelectorAll('a'));
  const articles = Array.from(document.querySelectorAll('article[data-menu]'));
  if (!links.length || !articles.length) return;

  const findArticle = (hash) => {
    const target = document.getElementById(hash.slice(1));
    return target?.closest('article[data-menu]') || null;
  };

  const selectMenu = () => {
    const selected = findArticle(window.location.hash);
    articles.forEach((article) => {
      article.hidden = Boolean(selected && article !== selected);
    });
    links.forEach((link) => {
      const hash = new URL(link.href).hash;
      const active = selected ? hash === '#' + selected.id : hash === '';
      if (active) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    });
  };

  navigation.addEventListener('click', (event) => {
    const link = event.target.closest('a');
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey ||
        event.shiftKey || event.altKey) return;
    const target = new URL(link.href);
    if (target.hash && !findArticle(target.hash)) return;
    event.preventDefault();
    if (window.location.hash !== target.hash) {
      window.history.pushState(null, '', target.pathname + target.search + target.hash);
    }
    selectMenu();
  });

  window.addEventListener('popstate', selectMenu);
  window.addEventListener('hashchange', selectMenu);
  selectMenu();
})();
