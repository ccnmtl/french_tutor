/* Shows who is signed in, with a sign-out button, in the navbar. */
(async function() {
    const res = await fetch('/api/me');
    if (res.status === 401) {
        window.location.reload();
        return;
    }
    if (!res.ok) return;
    const user = await res.json();

    const label = document.createElement('span');
    label.textContent = user.username +
        (user.is_faculty ? ' (Faculty)' : ' (Student)');

    const button = document.createElement('button');
    button.type = 'submit';
    button.textContent = 'Sign out';

    const form = document.createElement('form');
    form.method = 'post';
    form.action = '/api/auth/logout';
    form.className = 'nav-user';
    form.append(label, button);
    document.querySelector('.nav-inner, .navbar').append(form);
})();
