from flask import Flask, render_template, request
import pickle
import numpy as np

# Load pickle files
popular_df = pickle.load(open('popular.pkl', 'rb'))
pt = pickle.load(open('pt.pkl', 'rb'))
books = pickle.load(open('books.pkl', 'rb'))
similarity_score = pickle.load(open('similarity_score.pkl', 'rb'))

# Flask app
app = Flask(__name__)


# ---------------- HOME PAGE ---------------- #
@app.route('/')
def index():
    return render_template(
        'index.html',
        book_name=list(popular_df['Book-Title'].values),
        author=list(popular_df['Book-Author'].values),
        image=list(popular_df['Image-URL-M'].values),
        votes=list(popular_df['num_ratings'].values),
        ratings=list(popular_df['avg_rating'].values)
    )


# ---------------- RECOMMEND PAGE ---------------- #
@app.route('/recommend')
def recommend_ui():
    return render_template(
        'recommend.html',
        data=None,
        error=None,
        search_query=None
    )


# ---------------- RECOMMENDATION LOGIC ---------------- #
@app.route('/recommend_books', methods=['POST'])
def recommend():

    user_input = request.form.get('user_input')

    if user_input is None or user_input.strip() == "":
        return render_template(
            'recommend.html',
            data=[],
            error="Please enter a book title",
            search_query=user_input
        )

    # convert to lowercase
    user_input = user_input.lower()

    # find matching book titles
    matches = [title for title in pt.index if user_input in title.lower()]

    if len(matches) == 0:
        return render_template(
            'recommend.html',
            data=[],
            error="Book not found in database",
            search_query=user_input
        )

    # take first matched book
    book_name = matches[0]

    index = np.where(pt.index == book_name)[0][0]

    similar_items = sorted(
        list(enumerate(similarity_score[index])),
        key=lambda x: x[1],
        reverse=True
    )[1:5]

    data = []

    for i in similar_items:

        temp_df = books[books['Book-Title'] == pt.index[i[0]]]

        item = []

        item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Title'].values))
        item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Author'].values))
        item.extend(list(temp_df.drop_duplicates('Book-Title')['Image-URL-M'].values))

        data.append(item)

    return render_template(
        'recommend.html',
        data=data,
        error=None,
        search_query=user_input
    )

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ---------------- RUN SERVER ---------------- #
if __name__ == '__main__':
    app.run(debug=True)