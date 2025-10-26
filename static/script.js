// Wait for the DOM to be fully loaded before running the script
document.addEventListener("DOMContentLoaded", () => {
    
    // Get references to the form and other elements
    const registerForm = document.getElementById("register-form");
    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");
    const messageArea = document.getElementById("message-area");

    // Add a 'submit' event listener to the form
    registerForm.addEventListener("submit", async (event) => {
        // Prevent the form's default submission behavior
        event.preventDefault();

        // Clear any previous messages
        messageArea.textContent = "";
        messageArea.className = "message-box";

        // Get the values from the form
        const email = emailInput.value;
        const password = passwordInput.value;

        try {
            // Make the POST request to our FastAPI backend
            const response = await fetch("/users/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                // Send the email and password in the request body
                body: JSON.stringify({
                    email: email,
                    password: password,
                }),
            });

            // Parse the JSON response from the server
            const data = await response.json();

            if (response.ok) {
                // HTTP status code 200-299
                showSuccess(`User created successfully! ID: ${data.id}`);
                // Clear the form fields
                registerForm.reset();
            } else {
                // HTTP status code 400+
                // 'data.detail' is the error message from FastAPI
                showError(data.detail || "An unknown error occurred.");
            }
        } catch (error) {
            // This catches network errors (e.g., server is down)
            console.error("Registration failed:", error);
            showError("Could not connect to the server. Please try again later.");
        }
    });

    // Helper function to show a success message
    function showSuccess(message) {
        messageArea.textContent = message;
        messageArea.className = "message-box success";
    }

    // Helper function to show an error message
    function showError(message) {
        messageArea.textContent = message;
        messageArea.className = "message-box error";
    }
});
