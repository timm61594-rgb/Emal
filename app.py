from flask import Flask, request

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        email = request.form.get("email", "")
        Password = request.form.get("Password ", "")

        print("\n--- Login Submit---")
        print("Practice email:", email)
        print("Enter Password :", Enter Password )
        print("---------------------------")

        return "<h2>Sign in Fail</h2><p></p>"

    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Email Login</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
    </head>
    <body style="font-family:Arial;max-width:420px;margin:40px auto;padding:20px;">
        <h2>Email Login</h2>

        <p style="background:#fff3cd;padding:15px;">
        <strong></strong>
        </p>

        <form method="POST">
            <label>Email</label><br>
            <input name="email" type="email" required
                   placeholder="Email@example.com"
                   style="width:100%;padding:12px;box-sizing:border-box;"><br><br>

            <label>Password</label><br>
            <input name="Password" required
                   placeholder="Enter a fictional code"
                   style="width:100%;padding:12px;box-sizing:border-box;"><br><br>

            <button type="submit" style="padding:12px 20px;">
                Login details
            </button>
        </form>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
