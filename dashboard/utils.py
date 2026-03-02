import requests

def get_top_news():
    api_key = "38f353df34e3462391942b9f36997869"  # Your NewsAPI key
    url = "https://newsapi.org/v2/top-headlines"
    params = {
        "apiKey": api_key,
        "pageSize": 10,      # Number of articles to fetch
        "sortBy": "relevancy",  # Sort by relevance
        "country": "us",    
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        news_data = response.json()
        articles = news_data.get("articles", [])
        return articles  # Return the articles
    else:
        print(f"Error fetching news: {response.status_code}, {response.text}")
        return []  # Return an empty list if there's an error
