// About.jsx — what this project is and how it is built.

import { Link } from "react-router-dom";

function About() {
  return (
    <main className="page">
      <p className="eyebrow">About</p>
      <h1>A role-based full-stack website</h1>
      <p className="lead">
        PanelSpace is a bootcamp project built with React on the
        frontend, Django REST Framework on the backend, and MySQL
        (XAMPP / phpMyAdmin) as the database.
      </p>

      <div className="card-grid">
        <article className="panel-card">
          <h3>Frontend — React</h3>
          <p>
            Pages and panels are React components. React Router moves
            between Home, Register, Contact, the three login pages
            and the three dashboards without reloading.
          </p>
        </article>
        <article className="panel-card">
          <h3>Backend — Django</h3>
          <p>
            Django owns the truth: accounts, hashed passwords, login
            tokens and every permission rule. React only asks;
            Django decides.
          </p>
        </article>
        <article className="panel-card">
          <h3>Database — MySQL</h3>
          <p>
            Accounts live in the <code>auth_user</code> table, roles
            in <code>accounts_profile</code>, and contact messages in
            <code> accounts_contactmessage</code> — open phpMyAdmin
            and watch rows appear as you register.
          </p>
        </article>
      </div>

      <section className="section">
        <h2>The one idea to remember</h2>
        <p className="lead">
          Authentication asks <em>“who are you?”</em> — authorization
          asks <em>“what are you allowed to do?”</em> This project
          separates the two: three login doors prove who you are,
          and one permission rule in Django decides what your role
          may see, edit or delete.
        </p>
        <Link to="/contact" className="btn">Talk to us</Link>
      </section>
    </main>
  );
}

export default About;
