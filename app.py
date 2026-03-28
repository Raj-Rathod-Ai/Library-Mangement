import streamlit as st
import json
import random
import string
from pathlib import Path
from datetime import datetime

# ------------------ BACKEND ------------------

class Library:

    database = Path("library.json")

    data = {
        "books": [],
        "members": []
    }

    if database.exists():
        with open(database, "r") as f:
            content = f.read().strip()
            if content:
                data = json.loads(content)
    else:
        with open(database, "w") as f:
            json.dump(data, f, indent=4)

    @classmethod
    def save_data(cls):
        with open(cls.database, "w") as f:
            json.dump(cls.data, f, indent=4)

    @staticmethod
    def gen_id(prefix="B"):
        return prefix + "-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

    def add_book(self, title, author, copies):
        book = {
            "id": Library.gen_id(),
            "title": title,
            "author": author,
            "total_copies": copies,
            "available_copies": copies,
            "added_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        Library.data["books"].append(book)
        Library.save_data()
        return "Book added successfully!"

    def add_member(self, name, email):
        member = {
            "id": Library.gen_id("M"),
            "name": name,
            "email": email,
            "borrowed": []
        }
        Library.data["members"].append(member)
        Library.save_data()
        return "Member added successfully!"

    def borrow_book(self, member_id, book_id):
        member = next((m for m in Library.data["members"] if m["id"] == member_id), None)
        book = next((b for b in Library.data["books"] if b["id"] == book_id), None)

        if not member:
            return "Member not found"
        if not book:
            return "Book not found"
        if book["available_copies"] <= 0:
            return "No copies available"

        member["borrowed"].append({
            "book_id": book["id"],
            "title": book["title"],
            "borrowed_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        book["available_copies"] -= 1
        Library.save_data()
        return "Book borrowed successfully!"

    def return_book(self, member_id, book_title):
        member = next((m for m in Library.data["members"] if m["id"] == member_id), None)

        if not member:
            return "Member not found"

        for b in member["borrowed"]:
            if b["title"] == book_title:
                member["borrowed"].remove(b)

                book = next((bk for bk in Library.data["books"] if bk["id"] == b["book_id"]), None)
                if book:
                    book["available_copies"] += 1

                Library.save_data()
                return "Book returned successfully!"

        return "Book not found in borrowed list"


# ------------------ UI ------------------

lib = Library()

st.set_page_config(page_title="Library System", layout="wide")

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
body {
    background-color: #0e1117;
}
.card {
    padding: 20px;
    border-radius: 15px;
    background-color: #1c1f26;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.4);
    margin-bottom: 15px;
}
.title {
    font-size: 32px;
    font-weight: bold;
    color: #00ffd5;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown('<p class="title">📚 Library Management Dashboard</p>', unsafe_allow_html=True)

# ---------- STATS ----------
col1, col2, col3 = st.columns(3)

total_books = len(Library.data["books"])
total_members = len(Library.data["members"])
borrowed_books = sum(len(m["borrowed"]) for m in Library.data["members"])

col1.metric("📖 Total Books", total_books)
col2.metric("👥 Members", total_members)
col3.metric("📦 Borrowed", borrowed_books)

st.markdown("---")

# ---------- SIDEBAR ----------
menu = st.sidebar.radio(
    "📌 Navigation",
    ["Add Book", "View Books", "Add Member", "View Members", "Borrow Book", "Return Book"]
)

# ---------- ADD BOOK ----------
if menu == "Add Book":
    st.subheader("➕ Add New Book")

    col1, col2 = st.columns(2)

    with col1:
        title = st.text_input("📘 Book Title")
        author = st.text_input("✍️ Author")

    with col2:
        copies = st.number_input("📦 Copies", min_value=1)

    if st.button("🚀 Add Book", use_container_width=True):
        if title and author:
            st.success(lib.add_book(title, author, copies))
        else:
            st.warning("⚠️ Fill all fields")

# ---------- VIEW BOOKS ----------
elif menu == "View Books":
    st.subheader("📖 Books Collection")

    if Library.data["books"]:
        for book in Library.data["books"]:
            st.markdown(f"""
            <div class="card">
                <b>{book['title']}</b><br>
                Author: {book['author']}<br>
                Available: {book['available_copies']} / {book['total_copies']}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.warning("No books available")

# ---------- ADD MEMBER ----------
elif menu == "Add Member":
    st.subheader("👤 Add Member")

    col1, col2 = st.columns(2)

    with col1:
        name = st.text_input("👤 Name")

    with col2:
        email = st.text_input("📧 Email")

    if st.button("🚀 Add Member", use_container_width=True):
        if name and email:
            st.success(lib.add_member(name, email))
        else:
            st.warning("⚠️ Fill all fields")

# ---------- VIEW MEMBERS ----------
elif menu == "View Members":
    st.subheader("👥 Members")

    if Library.data["members"]:
        for m in Library.data["members"]:
            st.markdown(f"""
            <div class="card">
                <b>{m['name']}</b><br>
                Email: {m['email']}<br>
                Borrowed: {len(m['borrowed'])} books
            </div>
            """, unsafe_allow_html=True)
    else:
        st.warning("No members found")

# ---------- BORROW BOOK ----------
elif menu == "Borrow Book":
    st.subheader("📦 Borrow Book")

    members = Library.data["members"]
    books = Library.data["books"]

    if members and books:
        col1, col2 = st.columns(2)

        with col1:
            member_id = st.selectbox("👤 Select Member", [m["id"] for m in members])

        with col2:
            book_id = st.selectbox("📘 Select Book", [b["id"] for b in books])

        if st.button("🚀 Borrow", use_container_width=True):
            st.success(lib.borrow_book(member_id, book_id))
    else:
        st.warning("Add members and books first")

# ---------- RETURN BOOK ----------
elif menu == "Return Book":
    st.subheader("🔄 Return Book")

    members = Library.data["members"]

    if members:
        member_id = st.selectbox("👤 Select Member", [m["id"] for m in members])
        member = next((m for m in members if m["id"] == member_id), None)

        if member and member["borrowed"]:
            titles = [b["title"] for b in member["borrowed"]]
            selected = st.selectbox("📘 Select Book", titles)

            if st.button("🚀 Return", use_container_width=True):
                st.success(lib.return_book(member_id, selected))
        else:
            st.warning("No borrowed books")
    else:
        st.warning("No members available")
