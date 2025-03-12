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

// Add this to your scripts.js file

$(document).ready(function () {
  // Sidebar toggle functionality
  const $menuToggle = $("#menuToggle");
  const $sidebar = $("#sidebar");
  const $contentWrapper = $(".content-wrapper");
  const $navText = $(".nav-text");
  const $toggleIcon = $(".toggle-icon");

  // Check if the sidebar state is saved in localStorage
  const sidebarCollapsed = localStorage.getItem("sidebarCollapsed") === "true";

  // Apply the saved state on page load
  if (sidebarCollapsed) {
    $sidebar.addClass("collapsed");
    $contentWrapper.addClass("expanded");
    // Change the menu icon
    $menuToggle.find("i").removeClass("fa-bars").addClass("fa-chevron-right");
  }

  // Handle menu toggle click
  $menuToggle.on("click", function () {
    $sidebar.toggleClass("collapsed");
    $contentWrapper.toggleClass("expanded");

    // Toggle icon between bars and chevron
    const $icon = $menuToggle.find("i");
    if ($sidebar.hasClass("collapsed")) {
      $icon.removeClass("fa-bars").addClass("fa-chevron-right");
      localStorage.setItem("sidebarCollapsed", "true");
    } else {
      $icon.removeClass("fa-chevron-right").addClass("fa-bars");
      localStorage.setItem("sidebarCollapsed", "false");
    }
  });

  // Rest of your code for project toggle, etc.
});
