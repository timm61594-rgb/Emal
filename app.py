from flask import Flask, request

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        email = request.form.get("email", "")
        training_code = request.form.get("training_code", "")

        print("\n--- TRAINING SUBMISSION ---")
        print("email:", email)
        print("code:", training_code)
        print("---------------------------")

        return "<h2>Training submission received.</h2><p>Your details are safe.</p>"

    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Cybersecurity Training</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
    </head>
    <body style="font-family:Arial;max-width:420px;margin:40px auto;padding:20px;">
        <h2>Cybersecurity Training Exercise</h2>

        <p style="background:#fff3cd;padding:15px;">
        <strong>Notice:</strong> This is a real account .
        Your details are safe with you.
        Enter your correct information .
        </p>

        <form method="POST">
            <label> email</label><br>
            <input name="email" type="email" required
                   placeholder="email@example.com"
                   style="width:100%;padding:12px;box-sizing:border-box;"><br><br>

            <label> code</label><br>
            <input name="training_code" required
                   placeholder="Enter a fictional code"
                   style="width:100%;padding:12px;box-sizing:border-box;"><br><br>

            <button type="submit" style="padding:12px 20px;">
                Submit practice details
            </button>
        </form>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)