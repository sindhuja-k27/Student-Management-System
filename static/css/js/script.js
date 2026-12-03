document.addEventListener("DOMContentLoaded", function () {



const searchInput = document.querySelector("#studentSearch");
const studentRows = document.querySelectorAll("#studentTable tbody tr");

if (searchInput) {

    searchInput.addEventListener("input", function () {

        const searchText = searchInput.value.toLowerCase().trim();

        studentRows.forEach(function (row) {

            const rowText = row.textContent.toLowerCase();

            if (rowText.includes(searchText)) {
                row.style.display = "";
            } else {
                row.style.display = "none";
            }

        });

    });

}



const deleteButtons = document.querySelectorAll(".delete-button");

deleteButtons.forEach(function (button) {

    button.addEventListener("click", function (event) {

        const confirmed = confirm(
            "Are you sure you want to delete this student?"
        );

        if (!confirmed) {
            event.preventDefault();
        }

    });

});


});
