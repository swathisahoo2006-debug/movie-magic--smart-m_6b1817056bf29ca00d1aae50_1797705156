"""Run Movie Magic locally using Moto-mocked DynamoDB only."""

import os

# Set mock AWS configuration BEFORE importing boto3 or app.py.
os.environ["AWS_REGION"] = "ap-south-1"
os.environ["TICKETS_TABLE"] = "Tickets"
os.environ["MOVIES_TABLE"] = "Movies"
os.environ["SHOWS_TABLE"] = "Shows"
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
os.environ["AWS_SESSION_TOKEN"] = "testing"

from moto import mock_aws

# Start the AWS mock before creating any boto3 resources.
mock = mock_aws()
mock.start()

import boto3

REGION = "ap-south-1"
ddb = boto3.resource("dynamodb", region_name=REGION)
client = boto3.client("dynamodb", region_name=REGION)

# Create mock tables.
client.create_table(
    TableName="Tickets",
    KeySchema=[
        {"AttributeName": "show_id", "KeyType": "HASH"},
        {"AttributeName": "seat_id", "KeyType": "RANGE"},
    ],
    AttributeDefinitions=[
        {"AttributeName": "show_id", "AttributeType": "S"},
        {"AttributeName": "seat_id", "AttributeType": "S"},
    ],
    BillingMode="PAY_PER_REQUEST",
)

client.create_table(
    TableName="Movies",
    KeySchema=[{"AttributeName": "movie_id", "KeyType": "HASH"}],
    AttributeDefinitions=[
        {"AttributeName": "movie_id", "AttributeType": "S"}
    ],
    BillingMode="PAY_PER_REQUEST",
)

client.create_table(
    TableName="Shows",
    KeySchema=[
        {"AttributeName": "movie_id", "KeyType": "HASH"},
        {"AttributeName": "show_id", "KeyType": "RANGE"},
    ],
    AttributeDefinitions=[
        {"AttributeName": "movie_id", "AttributeType": "S"},
        {"AttributeName": "show_id", "AttributeType": "S"},
    ],
    BillingMode="PAY_PER_REQUEST",
)

# Sample movie catalogue.
movies = [
    {
        "movie_id": "mv001", "title": "Deep Drift",
        "genre": "Sci-Fi / Thriller", "language": "English",
        "duration_mins": 148, "rating": "UA", "imdb_rating": "8.8",
        "poster_url": "posters/tt1375666.svg",
        "description": "A skilled operative who steals secrets from deep within the subconscious is offered a chance at redemption: plant an idea instead of stealing one."
    },
    {
        "movie_id": "mv002", "title": "Beyond the Stars",
        "genre": "Sci-Fi / Drama", "language": "English",
        "duration_mins": 169, "rating": "UA", "imdb_rating": "8.7",
        "poster_url": "posters/tt0816692.svg",
        "description": "A team of explorers travels through a wormhole in deep space in a desperate attempt to ensure humanity's survival."
    },
    {
        "movie_id": "mv003", "title": "Chain Reaction",
        "genre": "Biography / Drama", "language": "English",
        "duration_mins": 180, "rating": "A", "imdb_rating": "8.4",
        "poster_url": "posters/tt15398776.svg",
        "description": "The story of a brilliant scientist and his role in a discovery that changes the world forever."
    },
    {
        "movie_id": "mv004", "title": "Vendetta",
        "genre": "Action / Drama", "language": "Hindi",
        "duration_mins": 169, "rating": "UA", "imdb_rating": "7.0",
        "poster_url": "posters/tt11304740.svg",
        "description": "A man driven by a personal vendetta sets out to rectify the wrongs in society, fulfilling a promise made years ago."
    },
    {
        "movie_id": "mv005", "title": "Multiverse Protocol",
        "genre": "Animation / Action", "language": "English",
        "duration_mins": 140, "rating": "U", "imdb_rating": "8.6",
        "poster_url": "posters/tt9362722.svg",
        "description": "A young hero catapults across the multiverse, encountering a team charged with protecting its very existence."
    },
    {
        "movie_id": "mv006", "title": "The Hidden Nation",
        "genre": "Action / Adventure", "language": "English",
        "duration_mins": 161, "rating": "UA", "imdb_rating": "6.7",
        "poster_url": "posters/tt6443346.svg",
        "description": "The people of a hidden nation fight to protect their home from intervening world powers in a time of mourning."
    },
]

movies_table = ddb.Table("Movies")
shows_table = ddb.Table("Shows")

with movies_table.batch_writer() as batch:
    for movie in movies:
        batch.put_item(Item=movie)

theatres = ["PVR Lower Parel", "INOX R-City Mall", "Cinepolis Andheri"]
show_times = ["10:00", "13:30", "17:00", "19:30", "22:00"]
show_dates = ["2026-07-01", "2026-07-02"]

with shows_table.batch_writer() as batch:
    for movie in movies:
        for theatre in theatres:
            for date in show_dates:
                for show_time in show_times:
                    show_id = (
                        f"{movie['movie_id']}#"
                        f"{theatre.replace(' ', '-')}#"
                        f"{date}#{show_time}"
                    )
                    batch.put_item(Item={
                        "movie_id": movie["movie_id"],
                        "show_id": show_id,
                        "theatre": theatre,
                        "show_date": date,
                        "show_time": show_time,
                    })

print("Mock DynamoDB ready: 6 movies and 180 showtimes.")

# Import Flask app only after Moto is active and tables exist.
from app import app

if __name__ == "__main__":
    try:
        app.run(host="127.0.0.1", port=5000, debug=False)
    finally:
        mock.stop()