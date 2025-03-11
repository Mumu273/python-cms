// Header dropdown functionality
$(document).ready(function () {
  // Toggle dropdown when clicking the chevron icon
  $("#profileDropdown").on("click", function (e) {
    e.stopPropagation();
    $("#userDropdown").toggleClass("show");
  });

  // Handle logout button click
  $("#logoutBtn").on("click", function (e) {
    e.preventDefault();
    // You can add additional logout logic here if needed
    // For example, clearing session storage, cookies, etc.
    window.location.href = "/login";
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
