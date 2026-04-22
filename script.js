/* GR8T DJ Landing - Interaction Layer */
document.addEventListener("DOMContentLoaded", () => {
  const header = document.querySelector(".site-header");
  const nav = document.querySelector(".nav");
  const navToggle = document.querySelector(".nav-toggle");
  const FALLBACK_IMAGE = "images/placeholder-fallback.jpg";

  /* Mobile navigation toggle */
  if (navToggle && nav) {
    navToggle.addEventListener("click", () => {
      const isOpen = nav.classList.toggle("nav-open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  /* Smooth scroll for in-page anchors with fixed-header offset */
  const anchorLinks = document.querySelectorAll('a[href^="#"]');
  anchorLinks.forEach((link) => {
    link.addEventListener("click", (event) => {
      const targetId = link.getAttribute("href");
      if (!targetId || targetId === "#") {
        return;
      }

      const target = document.querySelector(targetId);
      if (!target) {
        return;
      }

      event.preventDefault();

      const headerOffset = header ? header.offsetHeight + 14 : 0;
      const targetPosition = target.getBoundingClientRect().top + window.scrollY - headerOffset;

      window.scrollTo({
        top: targetPosition,
        behavior: "smooth"
      });

      if (nav && nav.classList.contains("nav-open")) {
        nav.classList.remove("nav-open");
        navToggle?.setAttribute("aria-expanded", "false");
      }
    });
  });

  /* Missing image fallback guard */
  const allImages = document.querySelectorAll("img");
  allImages.forEach((img) => {
    img.addEventListener("error", () => {
      if (img.dataset.fallbackApplied === "true") {
        return;
      }
      if (img.getAttribute("src") === FALLBACK_IMAGE) {
        return;
      }

      img.dataset.fallbackApplied = "true";
      img.src = FALLBACK_IMAGE;
    });
  });

  /* FAQ accordion with smooth expand/collapse */
  const initFaqAccordion = () => {
    const faqItems = document.querySelectorAll(".faq-item");
    if (!faqItems.length) {
      return;
    }

    faqItems.forEach((item) => {
      const trigger = item.querySelector(".faq-question");
      const panel = item.querySelector(".faq-answer");

      if (!trigger || !panel) {
        return;
      }

      trigger.addEventListener("click", () => {
        const isActive = item.classList.contains("active");

        faqItems.forEach((faqItem) => {
          faqItem.classList.remove("active");
          const faqButton = faqItem.querySelector(".faq-question");
          const faqPanel = faqItem.querySelector(".faq-answer");

          if (faqButton) {
            faqButton.setAttribute("aria-expanded", "false");
          }

          if (faqPanel) {
            faqPanel.style.maxHeight = "0px";
          }
        });

        if (!isActive) {
          item.classList.add("active");
          trigger.setAttribute("aria-expanded", "true");
          panel.style.maxHeight = `${panel.scrollHeight}px`;
        }
      });
    });
  };

  initFaqAccordion();

  /* Reveal-on-scroll animation */
  const revealItems = document.querySelectorAll(".reveal");

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries, revealObserver) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) {
            return;
          }

          entry.target.classList.add("in-view");
          revealObserver.unobserve(entry.target);
        });
      },
      {
        threshold: 0.15,
        rootMargin: "0px 0px -8% 0px"
      }
    );

    revealItems.forEach((item) => observer.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("in-view"));
  }

  /* Keep active accordion panel height in sync on resize */
  window.addEventListener("resize", () => {
    const activePanel = document.querySelector(".faq-item.active .faq-answer");
    if (activePanel) {
      activePanel.style.maxHeight = `${activePanel.scrollHeight}px`;
    }

    if (window.innerWidth > 820 && nav && nav.classList.contains("nav-open")) {
      nav.classList.remove("nav-open");
      navToggle?.setAttribute("aria-expanded", "false");
    }
  });
});
