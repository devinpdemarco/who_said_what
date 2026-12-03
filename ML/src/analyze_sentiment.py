# source: https://huggingface.co/sztal/erc-newsuse-valence

# load model
from functools import lru_cache

from transformers import AutoModel, AutoTokenizer, pipeline
import torch

BATCH_SIZE = 16
DEVICE = 0 if torch.cuda.is_available() else -1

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
        tokenizer=tokenizer,
        device=DEVICE,
        batch_size=BATCH_SIZE
    )


def get_bias_classifier():
    model_name = 'mlburnham/Political_DEBATE_large_v1.0'

    return pipeline(
        'zero-shot-classification',
        model = model_name,
        device=DEVICE,
        batch_size = BATCH_SIZE
    )

def predict_bias(texts, classifier):
    #hypothesis = 'This document is {}.'
    #labels = ['political', 'non-political']
    labels = {
        "left-wing or progressive": "left",
        "politically moderate or centrist": "center",
        "right-wing or conservative": "right"
    }

    hypothesis = 'The political perspective expressed in this article is {}.'

    results = classifier(
        sequences=texts, 
        candidate_labels=list(labels.keys()), 
        hypothesis_template = hypothesis, 
        multi_label=False,
        batch_size=BATCH_SIZE
    )

    return [
        {
            'label' : labels[result['labels'][0]],
            'confidence' : result['scores'][0]
        }
        for result in results
    ]
   

def predict_sentiment(texts, classifier):
    labels = {
        -1: 'negative',
        0: 'neutral',
        1: 'positive'
    }

    results = classifier(
        texts, 
        truncation=True, 
        max_length=512, 
        batch_size=BATCH_SIZE, 
        padding=True
    )

    return [
        {
            'label' : labels[result['sentiment']['label']],
            'confidence' : result['sentiment']['score']
        }

        for result in results
    ]

def run_sentiment_analysis(articles):

    analysis_results = []
    bias_classifier = get_bias_classifier()
    sentiment_classifier = get_classifier()

    for i in range(0, len(articles), BATCH_SIZE):
        batch_texts = []
        batch_ids = []
        for article in articles[i:BATCH_SIZE]:
            batch_ids.append(article['id'])
            batch_texts.append(article['cleaned_text'])

        sentiment_results = predict_sentiment(batch_texts, sentiment_classifier)
        bias_results = predict_bias(batch_texts, bias_classifier)

        for i, result in enumerate(sentiment_results):
            analysis_results.append(
                {
                    'article_id' : batch_ids[i],
                    'sentiment_scoring' : result,
                    'bias_scoring' : bias_results[i]
                }
            )

    return analysis_results
