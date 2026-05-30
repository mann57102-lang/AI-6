import time
import pandas as pd
from textblob import TextBlob
from colorama import init, Fore

init(autoreset=True)

try:
    movies_data = pd.read_csv("imdb_top_1000.csv")
except FileNotFoundError:
    print(Fore.RED + "Error: Movie dataset not found.")
    raise SystemExit

available_categories = sorted({
    item.strip()
    for values in movies_data["Genre"].dropna().str.split(", ")
    for item in values
})


def loading_animation():
    for _ in range(3):
        print(Fore.YELLOW + ".", end="", flush=True)
        time.sleep(0.5)


def sentiment_label(score):
    return (
        "Happy 😊" if score > 0
        else "Sad 😞" if score < 0
        else "Neutral 😐"
    )


def find_movies(category=None, mood_text=None, min_rating=None, limit=5):
    filtered_data = movies_data

    if category:
        filtered_data = filtered_data[
            filtered_data["Genre"].str.contains(category, case=False, na=False)
        ]

    if min_rating is not None:
        filtered_data = filtered_data[
            filtered_data["IMDB_Rating"] >= min_rating
        ]

    if filtered_data.empty:
        return "No matching movies found."

    filtered_data = filtered_data.sample(frac=1).reset_index(drop=True)

    recommendations = []
    check_sentiment = bool(mood_text)

    for _, movie in filtered_data.iterrows():
        description = movie.get("Overview")

        if pd.isna(description):
            continue

        polarity_score = TextBlob(description).sentiment.polarity

        if (not check_sentiment) or polarity_score >= 0:
            recommendations.append(
                (movie["Series_Title"], polarity_score)
            )

            if len(recommendations) == limit:
                break

    return recommendations if recommendations else "No matching movies found."


def display_movies(movie_list, username):
    print(Fore.YELLOW + f"\n🎬 Recommended Movies for {username}:\n")

    for index, (title, score) in enumerate(movie_list, start=1):
        print(
            f"{Fore.CYAN}{index}. 🍿 {title} "
            f"(Score: {score:.2f}, {sentiment_label(score)})"
        )


def choose_category():
    print(Fore.GREEN + "Movie Categories:")

    for index, category in enumerate(available_categories, start=1):
        print(f"{Fore.CYAN}{index}. {category}")

    while True:
        choice = input(
            Fore.YELLOW + "\nSelect category number or type category name: "
        ).strip()

        if choice.isdigit():
            position = int(choice)

            if 1 <= position <= len(available_categories):
                return available_categories[position - 1]

        choice = choice.title()

        if choice in available_categories:
            return choice

        print(Fore.RED + "Invalid category. Please try again.\n")


def choose_rating():
    while True:
        value = input(
            Fore.YELLOW +
            "Minimum IMDb Rating (7.6 - 9.3) or type 'skip': "
        ).strip()

        if value.lower() == "skip":
            return None

        try:
            rating_value = float(value)

            if 7.6 <= rating_value <= 9.3:
                return rating_value

            print(Fore.RED + "Rating must be between 7.6 and 9.3.\n")

        except ValueError:
            print(Fore.RED + "Please enter a valid number.\n")


print(Fore.BLUE + "🍿 Welcome to Smart Movie Finder! 🍿\n")

user = input(Fore.YELLOW + "Enter your name: ").strip()

print(Fore.GREEN + f"\nHello {user}! Let's discover some movies.\n")

selected_category = choose_category()

user_mood = input(
    Fore.YELLOW +
    "Tell me how you're feeling today: "
).strip()

print(Fore.BLUE + "\nAnalyzing your mood", end="", flush=True)
loading_animation()

mood_score = TextBlob(user_mood).sentiment.polarity

mood_result = (
    "Happy 😊" if mood_score > 0
    else "Sad 😞" if mood_score < 0
    else "Neutral 😐"
)

print(
    f"\n{Fore.GREEN}Mood Detected: "
    f"{mood_result} (Score: {mood_score:.2f})\n"
)

minimum_rating = choose_rating()

print(Fore.BLUE + "\nSearching for movies", end="", flush=True)
loading_animation()

movie_results = find_movies(
    category=selected_category,
    mood_text=user_mood,
    min_rating=minimum_rating,
    limit=5
)

if isinstance(movie_results, str):
    print(Fore.RED + movie_results)
else:
    display_movies(movie_results, user)

while True:
    again = input(
        Fore.YELLOW +
        "\nWould you like another set of recommendations? (yes/no): "
    ).strip().lower()

    if again == "no":
        print(
            Fore.GREEN +
            f"\nHave a great movie night, {user}! 🎥✨"
        )
        break

    elif again == "yes":
        movie_results = find_movies(
            category=selected_category,
            mood_text=user_mood,
            min_rating=minimum_rating,
            limit=5
        )

        if isinstance(movie_results, str):
            print(Fore.RED + movie_results)
        else:
            display_movies(movie_results, user)

    else:
        print(Fore.RED + "Please type yes or no.")
