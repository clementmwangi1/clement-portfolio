document.addEventListener("DOMContentLoaded", function () {

    // ==============================
    // SCROLL REVEAL ANIMATIONS
    // ==============================

    const elements = document.querySelectorAll(
        ".section-title, .about-content, .education-card, .skill-card, .project-card, .experience-card, .contact-intro, .contact-details, .social-links"
    );

    elements.forEach(function (element) {
        element.classList.add("reveal");
    });

    const observer = new IntersectionObserver(function (entries) {

        entries.forEach(function (entry) {

            if (entry.isIntersecting) {
                entry.target.classList.add("visible");
                observer.unobserve(entry.target);
            }

        });

    }, {
        threshold: 0.15
    });

    elements.forEach(function (element) {
        observer.observe(element);
    });


    // ==============================
    // ACTIVE NAVIGATION
    // ==============================

    const sections = document.querySelectorAll("section[id]");
    const navigationLinks = document.querySelectorAll(".nav-links a");

    const sectionObserver = new IntersectionObserver(function (entries) {

        entries.forEach(function (entry) {

            if (entry.isIntersecting) {

                navigationLinks.forEach(function (link) {
                    link.classList.remove("active");
                });

                const activeLink = document.querySelector(
                    '.nav-links a[href="#' + entry.target.id + '"]'
                );

                if (activeLink) {
                    activeLink.classList.add("active");
                }
            }

        });

    }, {
        rootMargin: "-35% 0px -55% 0px"
    });

    sections.forEach(function (section) {
        sectionObserver.observe(section);
    });


    // ==============================
    // SCROLL TO TOP BUTTON
    // ==============================

    const scrollTopButton = document.createElement("button");

    scrollTopButton.id = "scrollTop";
    scrollTopButton.innerHTML = "↑";
    scrollTopButton.setAttribute("aria-label", "Scroll to top");
    scrollTopButton.type = "button";

    document.body.appendChild(scrollTopButton);


    window.addEventListener("scroll", function () {

        if (window.scrollY > 500) {
            scrollTopButton.classList.add("show");
        } else {
            scrollTopButton.classList.remove("show");
        }

    });


    scrollTopButton.addEventListener("click", function () {

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });

    });


    // ==============================
    // PROJECT BUTTON EFFECT
    // ==============================

    const projectButtons = document.querySelectorAll(".project-card button");

    projectButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            const oldText = button.textContent;

            button.textContent = "Coming Soon...";
            button.disabled = true;

            setTimeout(function () {

                button.textContent = oldText;
                button.disabled = false;

            }, 2000);

        });

    });

});