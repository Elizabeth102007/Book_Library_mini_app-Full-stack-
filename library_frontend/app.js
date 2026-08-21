// Base URL pointing to your running FastAPI server
const API_URL = "http://127.0.0.1:8000/books";

// Helper function to read the user-provided API key from the input field
function getApiKey() {
  return document.getElementById("api-key").value;
}


// Helper function to extract and alert detailed error messages from FastAPI
async function handleApiError(response) {
  try {
    const errorData = await response.json();
    let errorMessage = "";

    // Check if FastAPI returned a list of Pydantic validation errors (422 status)
    if (Array.isArray(errorData.detail)) {
      errorMessage = errorData.detail
        .map(err => `- ${err.loc[err.loc.length - 1]}: ${err.msg}`)
        .join("\n");
    } else if (typeof errorData.detail === "object") {
      errorMessage = JSON.stringify(errorData.detail, null, 2);
    } else {
      errorMessage = errorData.detail || "Request failed";
    }

    alert(`Error (${response.status}):\n${errorMessage}`);
  } catch (e) {
    alert(`Error (${response.status}): An unexpected error occurred.`);
  }
}
// -------------------------------------------------------------
// 1. READ ALL BOOKS (GET /books with URL Query Parameters)
// -------------------------------------------------------------
async function loadBooks() {
  const container = document.getElementById("books-container");
  container.innerHTML = "<p>Loading books...</p>";

  // Read current filter field values
  const author = document.getElementById("filter-author").value.trim();
  const genre = document.getElementById("filter-genre").value.trim();
  const available = document.getElementById("filter-available").value;

  // Build query string dynamically using URLSearchParams
  const params = new URLSearchParams();
  if (author) params.append("author", author);
  if (genre) params.append("genre", genre);
  if (available !== "") params.append("available", available);

  const requestUrl = params.toString() ? `${API_URL}?${params.toString()}` : API_URL;

  const response = await fetch(requestUrl, {
    method: "GET",
    headers: { "X-API-Key": getApiKey() }
  });

  if (!response.ok) {
    await handleApiError(response);
    container.innerHTML = "<p>Failed to load books.</p>";
    return;
  }

  const books = await response.json();
  container.innerHTML = "";

  if (books.length === 0) {
    container.innerHTML = "<p>No books found matching your criteria.</p>";
    return;
  }

  // Iterate over books and display them dynamically
  books.forEach(book => {
    // Sanitize string quotes to prevent HTML breaking inside function attributes
    const safeTitle = book.title.replace(/'/g, "\\'");
    const safeAuthor = book.author.replace(/'/g, "\\'");
    const safeGenre = book.genre.replace(/'/g, "\\'");

    container.innerHTML += `
      <div class="book-item">
        <strong>${book.title}</strong> by ${book.author} <br>
        <small>Genre: ${book.genre} | Year: ${book.publication_year}</small><br>
        <small>ISBN: ${book.isbn}</small><br>
        <small>Status: ${book.available ? "✅ Available" : "❌ Checked Out"}</small>
        <div class="book-actions">
          <button class="btn-warning" onclick="populateEditForm(${book.id}, '${safeTitle}', '${safeAuthor}', '${book.isbn}', '${safeGenre}', ${book.publication_year}, ${book.available})">Edit</button>
          <button class="btn-danger" onclick="deleteBook(${book.id})">Delete</button>
        </div>
      </div>
    `;
  });
}

// Clears filter fields and refreshes the book list
function clearFilters() {
  document.getElementById("filter-author").value = "";
  document.getElementById("filter-genre").value = "";
  document.getElementById("filter-available").value = "";
  loadBooks();
}

// Automatically load books once the page finishes loading
window.onload = loadBooks;

// -------------------------------------------------------------
// 2. CREATE / UPDATE FORM DISPATCHER
// -------------------------------------------------------------
function handleFormSubmit() {
  const bookId = document.getElementById("book-id").value;
  if (bookId) {
    updateBook(bookId);
  } else {
    addBook();
  }
}

// -------------------------------------------------------------
// 3. CREATE A BOOK (POST /books)
// -------------------------------------------------------------
async function addBook() {
  const newBookData = getFormData();
  if (!newBookData) return;

  const response = await fetch(API_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": getApiKey()
    },
    body: JSON.stringify(newBookData)
  });

  if (response.ok) {
    alert("Book added successfully!");
    resetForm();
    loadBooks();
  } else {
    await handleApiError(response);
  }
}

// -------------------------------------------------------------
// 4. UPDATE A BOOK (PUT /books/{book_id})
// -------------------------------------------------------------
function populateEditForm(id, title, author, isbn, genre, year, available) {
  document.getElementById("book-id").value = id;
  document.getElementById("title").value = title;
  document.getElementById("author").value = author;
  document.getElementById("isbn").value = isbn;
  document.getElementById("genre").value = genre;
  document.getElementById("year").value = year;
  document.getElementById("available").value = available ? "true" : "false";

  document.getElementById("form-title").innerText = "Edit Book";
  document.getElementById("submit-btn").innerText = "Update Book";
  document.getElementById("cancel-btn").style.display = "inline-block";
}

async function updateBook(bookId) {
  const updatedBookData = getFormData();
  if (!updatedBookData) return;

  const response = await fetch(`${API_URL}/${bookId}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": getApiKey()
    },
    body: JSON.stringify(updatedBookData)
  });

  if (response.ok) {
    alert("Book updated successfully!");
    resetForm();
    loadBooks();
  } else {
    await handleApiError(response);
  }
}

// -------------------------------------------------------------
// 5. DELETE A BOOK (DELETE /books/{book_id})
// -------------------------------------------------------------
async function deleteBook(bookId) {
  if (!confirm("Are you sure you want to delete this book?")) return;

  const response = await fetch(`${API_URL}/${bookId}`, {
    method: "DELETE",
    headers: { "X-API-Key": getApiKey() }
  });

  if (response.ok) {
    alert("Book deleted!");
    loadBooks();
  } else {
    await handleApiError(response);
  }
}

// -------------------------------------------------------------
// HELPER FUNCTIONS
// -------------------------------------------------------------
function getFormData() {
  const title = document.getElementById("title").value.trim();
  const author = document.getElementById("author").value.trim();
  const isbn = document.getElementById("isbn").value.trim();
  const genre = document.getElementById("genre").value.trim();
  const yearVal = document.getElementById("year").value;
  // Convert select option string ("true"/"false") to actual JS boolean
  const isAvailable = document.getElementById("available").value === "true";

  if (!title || !author || !isbn || !genre || !yearVal) {
    alert("Please fill in all form fields.");
    return null;
  }

  return {
    title: title,
    author: author,
    isbn: isbn,
    genre: genre,
    publication_year: parseInt(yearVal),
    available: isAvailable
  };
}

function resetForm() {
  document.getElementById("book-id").value = "";
  document.getElementById("title").value = "";
  document.getElementById("author").value = "";
  document.getElementById("isbn").value = "";
  document.getElementById("genre").value = "";
  document.getElementById("year").value = "";
  document.getElementById("available").value = "true";

  document.getElementById("form-title").innerText = "Add a New Book";
  document.getElementById("submit-btn").innerText = "Save Book";
  document.getElementById("cancel-btn").style.display = "none";
}