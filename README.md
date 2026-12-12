

# AutoOrçamento - Sistema de Orçamentos para Películas e PPF

#### Description:

AutoOrçamento is a web application built with Flask, SQLite, HTML, CSS, and Bootstrap to help automotive and residential window film installers organize clients and service quotes in one place.

I chose this project because I work with automotive window film installation and saw how easy it is to lose track of pending quotes when everything is scattered across messaging apps and spreadsheets. My goal was to apply the concepts learned during CS50x—especially from Weeks 7, 8, and 9—to solve a real everyday problem using a simple, clean, and functional web app.

### Features
- **User Authentication:** Users can register, log in, and log out securely. Passwords are stored as hashes using `werkzeug.security`, and each user only sees their own clients and quotes.
- **Client Management:** A dedicated page (`/clients`) to register and list clients with their name, phone number, and vehicle information.
- **Quote Creation:** A form (`/new_quote`) where users select a registered client, describe the service (e.g., full tint, frontal PPF), specify the film type, and enter the price.
- **Dashboard & Totals:** The home page (`/`) lists all quotes in a table, shows the total value of approved quotes and pending quotes, and allows updating each quote's status (`Pendente`, `Aprovado`, or `Cancelado`) or deleting a quote.

### Project Structure
- `app.py`: Contains the Flask application setup, database connection using `cs50.SQL`, and all routes (`/`, `/clients`, `/new_quote`, `/update_status`, `/delete_quote`, `/login`, `/logout`, `/register`).
- `helpers.py`: Includes the `login_required` decorator (adapted from CS50x Finance) and the `brl` Jinja filter to format numbers as Brazilian Real (`R$`).
- `project.db`: SQLite database with three relational tables: `users`, `clients`, and `quotes`, linked via foreign keys (`user_id` and `client_id`).
- `templates/`: Contains all HTML templates extending `layout.html` (`index.html`, `clients.html`, `new_quote.html`, `login.html`, `register.html`).
- `static/styles.css`: Simple custom CSS adjustments on top of Bootstrap 5.
- `requirements.txt`: Lists the Python dependencies (`cs50`, `Flask`, `Flask-Session`, `requests`).

### Design Choices
I chose **SQLite** and **Flask** because they were taught directly in CS50x and are lightweight enough to run anywhere without complex server configuration. Using a separate `clients` table instead of duplicating client info inside `quotes` keeps the database normalized and avoids repeating data when the same client requests multiple quotes. I also formatted values in BRL using a custom Jinja filter so the application feels realistic for daily use in Brazil.
