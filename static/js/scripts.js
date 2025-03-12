// Header dropdown functionality
$(document).ready(function () {
  // Toggle dropdown when clicking the chevron icon
  $("#profileDropdown").on("click", function (e) {
    e.stopPropagation();
    $("#userDropdown").toggleClass("show");
  });

  // Close dropdown when clicking elsewhere on the page
  $(document).on("click", function (e) {
    if (
      !$("#userDropdown").is(e.target) &&
      $("#userDropdown").has(e.target).length === 0 &&
      !$("#profileDropdown").is(e.target)
    ) {
      $("#userDropdown").removeClass("show");
    }
  });
});

$(document).ready(function () {
  // Sidebar toggle functionality
  $("#menuToggle").on("click", function () {
    $("#sidebar").toggleClass("collapsed");

    // If you have a main content area, adjust it when sidebar collapses
    $(".content-wrapper").toggleClass("expanded");
  });

  // Submenu toggle functionality
  $(".category-header").on("click", function (e) {
    // Prevent triggering if clicking on the link inside category header
    if (
      $(e.target).closest("a").length === 0 ||
      $(e.target).hasClass("category-header")
    ) {
      // Get the next sibling which should be the submenu
      const $submenu = $(this).next(".category-items");

      // Toggle the submenu visibility
      $submenu.toggleClass("show");

      // Toggle the chevron icon
      const $chevron = $(this).find(".toggle-icon");
      $chevron.toggleClass("fa-chevron-down fa-chevron-up");

      // Prevent the event from bubbling up
      e.stopPropagation();
    }
  });

  // Close submenus when clicking elsewhere
  $(document).on("click", function (e) {
    if (!$(e.target).closest(".category").length) {
      // Close all open submenus
      $(".category-items.show").removeClass("show");

      // Reset all chevron icons
      $(".category-header .toggle-icon.fa-chevron-up")
        .removeClass("fa-chevron-up")
        .addClass("fa-chevron-down");
    }
  });

  // Allow category links to work without toggling submenu
  $(".category-header a").on("click", function (e) {
    e.stopPropagation();
  });

  // Initialize: hide all submenus by default
  $(".category-items").removeClass("show");
});
