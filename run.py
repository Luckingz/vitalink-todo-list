from app import create_app

app = create_app()

if __name__ == "__main__":
    print("Starting To-Do List application...")
    app.run(debug=True)