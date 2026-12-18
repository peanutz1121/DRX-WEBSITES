// Layout tab: move sections up/down and keep their hidden order numbers in sync
(() => {
  const list = document.querySelector("#order-list");
  if (!list) return;
  const renumber = () => [...list.children].forEach((li, n) => {
    li.querySelector('input[name$="-order"]').value = (n + 1) * 10;
    li.querySelector(".up").disabled = n === 0;
    li.querySelector(".down").disabled = n === list.children.length - 1;
  });
  list.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    const li = b.closest("li");
    if (b.classList.contains("up") && li.previousElementSibling) li.previousElementSibling.before(li);
    if (b.classList.contains("down") && li.nextElementSibling) li.nextElementSibling.after(li);
    renumber(); b.disabled ? li.querySelector("button:not(:disabled)").focus() : b.focus();
  });
  renumber();
})();
