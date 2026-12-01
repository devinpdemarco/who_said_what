# source: https://huggingface.co/sztal/erc-newsuse-valence

# load model
from functools import lru_cache

from transformers import AutoModel, AutoTokenizer, pipeline
import numpy as np

@lru_cache(maxsize=1)
def get_classifier():
    model_name = 'sztal/erc-newsuse-valence'

    # downloads pretrained model
    model = AutoModel.from_pretrained(
        model_name,
        trust_remote_code=True
    )

    # loads tokenizer the model expects
    tokenizer = AutoTokenizer.from_pretrained(
        model.config.base_name_or_path
    )

    # wraps the model and tokenizer into a reusable inference interface
    return pipeline(
        'text-multi-classification',
        model=model,
        tokenizer=tokenizer
    )


def get_political_classifier():
    model_name = 'mlburnham/Political_DEBATE_large_v1.0'
    batch_size = 32

    return pipeline(
        'zero-shot-classification',
        model = model_name,
        batch_size = batch_size
    )

def predict_political_sentiment(text, classifier):
    #hypothesis = 'This document is {}.'
    #labels = ['political', 'non-political']
    LABELS = {
        "liberal": "left",
        "centrist": "center",
        "conservative": "right"
    }
    
    hypothesis = 'The political views expressed in this article are {}.'
   

    result = classifier(text, list(LABELS.keys()), hypothesis_template = hypothesis, multi_label=False, truncation=True)


    return { 
        'label' : LABELS[result['labels'][0]],
        'confidence' : result['scores'][0]
    }
   

def predict_sentiment(text, classifier):
    LABELS = {
        -1 : 'negative',
        0 : 'neutral',
        1 : 'positive'
    }

    result = classifier(text, truncation=True, max_length=512)
    prediction = result['sentiment']

    return {
        'label' : LABELS[prediction['label']],
        'confidence' : float(prediction['score'])
    }

def run_sentiment_analysis(articles):
    results = []

    political_classifier = get_political_classifier()
    classifier = get_classifier()

    for article in articles[:5]:
        article_id = article['id']
        text = article['cleaned_text']

        sentiment_analysis = predict_sentiment(text, classifier)
        sentiment_label = sentiment_analysis['label']
        sentiment_confidence = sentiment_analysis['confidence']
        
        bias_analysis = predict_political_sentiment(text, political_classifier)
        bias_label = bias_analysis['label']
        bias_confidence = bias_analysis['confidence']

        results.append(
            {
                'article_id' : article_id,

                'sentiment_scoring': {
                    'label' : sentiment_label,
                    'confidence' : sentiment_confidence
                },

                'political_bias' : {
                    'label' : bias_label,
                    'confidence' : bias_confidence
                }
            }
        )

    return results

