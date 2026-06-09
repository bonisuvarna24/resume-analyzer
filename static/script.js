// Future Enhancements

function showLoading() {

    const btn = document.querySelector("button");

    if(btn){
        btn.innerHTML = "Processing...";
        btn.disabled = true;
    }
}

document.addEventListener("DOMContentLoaded", () => {

    const forms = document.querySelectorAll("form");

    forms.forEach(form => {

        form.addEventListener("submit", () => {

            showLoading();

        });

    });

});