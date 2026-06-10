// Confirm before renting equipment
function confirmRent() {
  return confirm("Are you sure you want to rent this equipment?");
}

// Confirm before logout
function confirmLogout() {
  return confirm("Are you sure you want to logout?");
}

// Search function for equipment table
function searchEquipment() {
  let input = document.getElementById("searchInput").value.toLowerCase();
  let table = document.getElementById("equipmentTable");
  let rows = table.getElementsByTagName("tr");

  for (let i = 1; i < rows.length; i++) {
    let rowText = rows[i].innerText.toLowerCase();
    rows[i].style.display = rowText.includes(input) ? "" : "none";
  }
}