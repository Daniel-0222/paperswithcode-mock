/* ============================================================
   Papers with Code - Mock Site JavaScript
   Vanilla JS, no frameworks required
   ============================================================ */

(function () {
  "use strict";

  /* ---------------------------------------------------------
     Utility Helpers
     --------------------------------------------------------- */

  /**
   * Debounce: delays invocation of `fn` until `delay` ms after
   * the last call.
   */
  function debounce(fn, delay) {
    var timer;
    return function () {
      var context = this;
      var args = arguments;
      clearTimeout(timer);
      timer = setTimeout(function () {
        fn.apply(context, args);
      }, delay);
    };
  }

  /**
   * Lightweight wrapper around fetch that returns parsed JSON.
   */
  function jsonRequest(url, options) {
    options = options || {};
    options.headers = Object.assign(
      { "Content-Type": "application/json", "X-Requested-With": "XMLHttpRequest" },
      options.headers || {}
    );
    return fetch(url, options).then(function (response) {
      if (!response.ok) {
        throw new Error("HTTP " + response.status);
      }
      return response.json();
    });
  }

  /**
   * Build a URL by merging `params` into the current query string.
   */
  function buildUrl(params) {
    var url = new URL(window.location.href);
    Object.keys(params).forEach(function (key) {
      if (params[key] === null || params[key] === undefined) {
        url.searchParams.delete(key);
      } else {
        url.searchParams.set(key, params[key]);
      }
    });
    return url.toString();
  }

  /* ---------------------------------------------------------
     Star Button Toggle
     --------------------------------------------------------- */

  function initStarButtons() {
    document.addEventListener("click", function (e) {
      var btn = e.target.closest(".star-btn");
      if (!btn) return;
      e.preventDefault();

      var paperId = btn.getAttribute("data-paper-id");
      if (!paperId) return;

      btn.disabled = true;

      jsonRequest("/paper/" + paperId + "/star", { method: "POST" })
        .then(function (data) {
          btn.classList.toggle("starred", data.starred);
          var countEl = btn.querySelector(".star-count");
          if (countEl && data.star_count !== undefined) {
            countEl.textContent = data.star_count;
          }
        })
        .catch(function (err) {
          console.error("Star toggle failed:", err);
        })
        .finally(function () {
          btn.disabled = false;
        });
    });
  }

  /* ---------------------------------------------------------
     Search Autocomplete
     --------------------------------------------------------- */

  function initSearchAutocomplete() {
    var searchInputs = document.querySelectorAll("[data-search-autocomplete]");

    searchInputs.forEach(function (input) {
      var wrapper = input.closest(".navbar-search") || input.parentElement;
      var dropdown = wrapper.querySelector(".search-autocomplete");
      if (!dropdown) {
        dropdown = document.createElement("div");
        dropdown.className = "search-autocomplete";
        wrapper.appendChild(dropdown);
      }

      var activeIndex = -1;

      var fetchSuggestions = debounce(function (query) {
        if (query.length < 2) {
          dropdown.classList.remove("active");
          dropdown.innerHTML = "";
          return;
        }

        jsonRequest("/api/search/autocomplete?q=" + encodeURIComponent(query))
          .then(function (data) {
            if (!data.results || data.results.length === 0) {
              dropdown.classList.remove("active");
              dropdown.innerHTML = "";
              return;
            }

            dropdown.innerHTML = data.results
              .map(function (item, index) {
                return (
                  '<div class="search-autocomplete-item" data-index="' +
                  index +
                  '" data-url="' +
                  (item.url || "#") +
                  '">' +
                  '<span class="item-type">' +
                  (item.type || "paper") +
                  "</span> " +
                  escapeHtml(item.title || item.name || "") +
                  "</div>"
                );
              })
              .join("");

            activeIndex = -1;
            dropdown.classList.add("active");
          })
          .catch(function () {
            dropdown.classList.remove("active");
          });
      }, 300);

      input.addEventListener("input", function () {
        fetchSuggestions(input.value.trim());
      });

      input.addEventListener("keydown", function (e) {
        var items = dropdown.querySelectorAll(".search-autocomplete-item");
        if (!items.length) return;

        if (e.key === "ArrowDown") {
          e.preventDefault();
          activeIndex = Math.min(activeIndex + 1, items.length - 1);
          updateActiveItem(items);
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          activeIndex = Math.max(activeIndex - 1, 0);
          updateActiveItem(items);
        } else if (e.key === "Enter" && activeIndex >= 0) {
          e.preventDefault();
          var url = items[activeIndex].getAttribute("data-url");
          if (url && url !== "#") {
            window.location.href = url;
          }
        } else if (e.key === "Escape") {
          dropdown.classList.remove("active");
          activeIndex = -1;
        }
      });

      dropdown.addEventListener("click", function (e) {
        var item = e.target.closest(".search-autocomplete-item");
        if (!item) return;
        var url = item.getAttribute("data-url");
        if (url && url !== "#") {
          window.location.href = url;
        }
      });

      // Close dropdown when clicking outside
      document.addEventListener("click", function (e) {
        if (!wrapper.contains(e.target)) {
          dropdown.classList.remove("active");
          activeIndex = -1;
        }
      });

      function updateActiveItem(items) {
        items.forEach(function (el, i) {
          el.classList.toggle("active", i === activeIndex);
        });
      }
    });
  }

  function escapeHtml(str) {
    var div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }

  /* ---------------------------------------------------------
     Comment Form Submission (AJAX)
     --------------------------------------------------------- */

  function initCommentForms() {
    document.addEventListener("submit", function (e) {
      var form = e.target.closest(".comment-form form, form.comment-form");
      if (!form) return;
      e.preventDefault();

      var url = form.getAttribute("action") || window.location.pathname + "/comment";
      var textarea = form.querySelector("textarea");
      var body = textarea ? textarea.value.trim() : "";

      if (!body) {
        showFlash("Please write a comment before submitting.", "error");
        return;
      }

      var submitBtn = form.querySelector('button[type="submit"], input[type="submit"]');
      if (submitBtn) submitBtn.disabled = true;

      jsonRequest(url, {
        method: "POST",
        body: JSON.stringify({ body: body }),
      })
        .then(function (data) {
          // Append new comment to the list
          var list = document.querySelector(".comment-list");
          if (list && data.comment) {
            var commentEl = document.createElement("div");
            commentEl.className = "comment";
            commentEl.innerHTML =
              '<div class="comment-header">' +
              '<div class="comment-avatar">' +
              escapeHtml((data.comment.author || "U").charAt(0).toUpperCase()) +
              "</div>" +
              '<span class="comment-author">' +
              escapeHtml(data.comment.author || "You") +
              "</span>" +
              '<span class="comment-date">just now</span>' +
              "</div>" +
              '<div class="comment-body">' +
              escapeHtml(data.comment.body || body) +
              "</div>";
            list.appendChild(commentEl);
          }

          // Clear the textarea
          if (textarea) textarea.value = "";
          showFlash("Comment posted successfully.", "success");
        })
        .catch(function (err) {
          console.error("Comment submission failed:", err);
          showFlash("Failed to post comment. Please try again.", "error");
        })
        .finally(function () {
          if (submitBtn) submitBtn.disabled = false;
        });
    });
  }

  /* ---------------------------------------------------------
     Sort Selector
     --------------------------------------------------------- */

  function initSortSelector() {
    document.addEventListener("change", function (e) {
      if (!e.target.classList.contains("sort-select")) return;
      var value = e.target.value;
      window.location.href = buildUrl({ sort: value, page: null });
    });
  }

  /* ---------------------------------------------------------
     Filter Tab Clicks
     --------------------------------------------------------- */

  function initFilterTabs() {
    document.addEventListener("click", function (e) {
      var tab = e.target.closest(".filter-tab");
      if (!tab) return;

      // If it's already a plain <a> tag, let the browser navigate
      if (tab.tagName === "A" && tab.getAttribute("href")) return;

      e.preventDefault();

      var area = tab.getAttribute("data-area") || tab.getAttribute("data-category") || null;
      var paramName = tab.hasAttribute("data-category") ? "category" : "area";
      var params = { page: null };
      params[paramName] = area;

      window.location.href = buildUrl(params);
    });
  }

  /* ---------------------------------------------------------
     Pagination
     --------------------------------------------------------- */

  function initPagination() {
    document.addEventListener("click", function (e) {
      var link = e.target.closest(".pagination .page-link");
      if (!link) return;
      if (link.classList.contains("disabled") || link.classList.contains("active")) {
        e.preventDefault();
        return;
      }

      // If it's already a regular <a> with href, let the browser handle it
      if (link.tagName === "A" && link.getAttribute("href") && link.getAttribute("href") !== "#") {
        return;
      }

      e.preventDefault();
      var page = link.getAttribute("data-page");
      if (page) {
        window.location.href = buildUrl({ page: page });
      }
    });
  }

  /* ---------------------------------------------------------
     Expandable Abstracts (Show More / Show Less)
     --------------------------------------------------------- */

  function initExpandableAbstracts() {
    // Set up initial state for truncated abstracts
    document.querySelectorAll(".paper-abstract.truncated").forEach(function (el) {
      // Only add toggle if text is actually overflowing
      if (el.scrollHeight > el.clientHeight + 2) {
        var toggle = document.createElement("button");
        toggle.className = "expand-toggle";
        toggle.textContent = "Show more";
        toggle.setAttribute("aria-expanded", "false");
        el.insertAdjacentElement("afterend", toggle);
      }
    });

    document.addEventListener("click", function (e) {
      if (!e.target.classList.contains("expand-toggle")) return;

      var toggle = e.target;
      var abstract = toggle.previousElementSibling;
      if (!abstract) return;

      var isExpanded = toggle.getAttribute("aria-expanded") === "true";

      if (isExpanded) {
        abstract.classList.add("truncated");
        toggle.textContent = "Show more";
        toggle.setAttribute("aria-expanded", "false");
      } else {
        abstract.classList.remove("truncated");
        toggle.textContent = "Show less";
        toggle.setAttribute("aria-expanded", "true");
      }
    });
  }

  /* ---------------------------------------------------------
     Client-side Table Sorting
     --------------------------------------------------------- */

  function initTableSorting() {
    document.addEventListener("click", function (e) {
      var th = e.target.closest("th.sortable");
      if (!th) return;

      var table = th.closest("table");
      if (!table) return;

      var thead = table.querySelector("thead");
      var tbody = table.querySelector("tbody");
      if (!thead || !tbody) return;

      var headers = Array.from(thead.querySelectorAll("th"));
      var colIndex = headers.indexOf(th);
      if (colIndex === -1) return;

      // Determine sort direction
      var currentDir = th.classList.contains("sort-asc")
        ? "asc"
        : th.classList.contains("sort-desc")
        ? "desc"
        : "none";
      var newDir = currentDir === "asc" ? "desc" : "asc";

      // Clear existing sort indicators
      headers.forEach(function (h) {
        h.classList.remove("sort-asc", "sort-desc");
      });
      th.classList.add("sort-" + newDir);

      // Sort rows
      var rows = Array.from(tbody.querySelectorAll("tr"));
      rows.sort(function (a, b) {
        var cellA = a.querySelectorAll("td")[colIndex];
        var cellB = b.querySelectorAll("td")[colIndex];
        if (!cellA || !cellB) return 0;

        var valA = cellA.getAttribute("data-sort-value") || cellA.textContent.trim();
        var valB = cellB.getAttribute("data-sort-value") || cellB.textContent.trim();

        // Attempt numeric comparison
        var numA = parseFloat(valA);
        var numB = parseFloat(valB);
        if (!isNaN(numA) && !isNaN(numB)) {
          return newDir === "asc" ? numA - numB : numB - numA;
        }

        // Fall back to string comparison
        var cmp = valA.localeCompare(valB, undefined, { numeric: true, sensitivity: "base" });
        return newDir === "asc" ? cmp : -cmp;
      });

      // Re-append sorted rows
      rows.forEach(function (row) {
        tbody.appendChild(row);
      });
    });
  }

  /* ---------------------------------------------------------
     Mobile Nav Toggle (Hamburger Menu)
     --------------------------------------------------------- */

  function initMobileNav() {
    var toggle = document.querySelector(".nav-toggle");
    if (!toggle) return;

    toggle.addEventListener("click", function () {
      var nav = document.querySelector(".navbar-nav");
      var right = document.querySelector(".navbar-right");

      if (nav) nav.classList.toggle("open");
      if (right) right.classList.toggle("open");

      var expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
    });

    // Close mobile nav when clicking outside
    document.addEventListener("click", function (e) {
      if (e.target.closest(".navbar")) return;
      var nav = document.querySelector(".navbar-nav.open");
      var right = document.querySelector(".navbar-right.open");
      if (nav) nav.classList.remove("open");
      if (right) right.classList.remove("open");
      if (toggle) toggle.setAttribute("aria-expanded", "false");
    });
  }

  /* ---------------------------------------------------------
     Smooth Scroll for Anchor Links
     --------------------------------------------------------- */

  function initSmoothScroll() {
    document.addEventListener("click", function (e) {
      var link = e.target.closest('a[href^="#"]');
      if (!link) return;

      var targetId = link.getAttribute("href");
      if (!targetId || targetId === "#") return;

      var target = document.querySelector(targetId);
      if (!target) return;

      e.preventDefault();
      var offset = parseInt(
        getComputedStyle(document.documentElement).getPropertyValue("--navbar-height") || "56",
        10
      );
      var top = target.getBoundingClientRect().top + window.pageYOffset - offset - 12;

      window.scrollTo({ top: top, behavior: "smooth" });

      // Update URL hash without jumping
      if (history.pushState) {
        history.pushState(null, null, targetId);
      }
    });
  }

  /* ---------------------------------------------------------
     Flash Message Auto-dismiss
     --------------------------------------------------------- */

  function initFlashMessages() {
    var messages = document.querySelectorAll(".flash-message");
    messages.forEach(function (msg) {
      scheduleDismiss(msg);
    });

    // Close button handler
    document.addEventListener("click", function (e) {
      if (!e.target.closest(".flash-close")) return;
      var msg = e.target.closest(".flash-message");
      if (msg) dismissFlash(msg);
    });
  }

  function scheduleDismiss(el) {
    setTimeout(function () {
      dismissFlash(el);
    }, 5000);
  }

  function dismissFlash(el) {
    if (!el || el.classList.contains("fade-out")) return;
    el.classList.add("fade-out");
    el.addEventListener("animationend", function () {
      el.remove();
    });
  }

  /**
   * Programmatically show a flash message.
   */
  function showFlash(message, type) {
    type = type || "info";
    var container = document.querySelector(".flash-messages");
    if (!container) {
      container = document.createElement("div");
      container.className = "flash-messages";
      document.body.appendChild(container);
    }

    var el = document.createElement("div");
    el.className = "flash-message " + type;
    el.innerHTML =
      escapeHtml(message) +
      ' <button class="flash-close" aria-label="Dismiss">&times;</button>';
    container.appendChild(el);
    scheduleDismiss(el);
  }

  // Expose showFlash globally so templates can use it
  window.showFlash = showFlash;

  /* ---------------------------------------------------------
     Initialise Everything on DOMContentLoaded
     --------------------------------------------------------- */

  function init() {
    initStarButtons();
    initSearchAutocomplete();
    initCommentForms();
    initSortSelector();
    initFilterTabs();
    initPagination();
    initExpandableAbstracts();
    initTableSorting();
    initMobileNav();
    initSmoothScroll();
    initFlashMessages();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
