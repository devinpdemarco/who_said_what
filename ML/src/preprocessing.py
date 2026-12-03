import nltk
from nltk.corpus import stopwords
#nltk.download('stopwords')
nltk.download('punkt')
nltk.download('punkt_tab')

def preprocess_data(data):

    # data preprocessing
    # basic cleaning of document text and removal of basic punctuation
    # source: https://medium.com/@danielafrimi/text-clustering-using-nlp-techniques-c2e6b08b6e95

    return [doc.lower().strip() for doc in data]

# put data in the format matching nidya's data pipeline
def structure_data(data):
    articles = []
    for i, doc in enumerate(data):
        articles.append(
            {
                'id':i,
                'cleaned_text':doc
            }
        )

    return articles