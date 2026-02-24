import requests

def emotion_detector(text_to_analyse):
    """The function take a review as  text, and analyse with the emotion detector"""
    url='https://sn-watson-emotion.labs.skills.network/v1/watson.runtime.nlp.v1/NlpService/EmotionPredict'
    headers= {"grpc-metadata-mm-model-id": "emotion_aggregated-workflow_lang_en_stock"}
    myobj= { "raw_document": { "text": text_to_analyse } }
    response = requests.post(url, json = myobj, headers=headers)

    return response.text


#formatted_response = json.loads(response.text)
   #if response.status_code == 200:
   #     label = formatted_response['documentSentiment']['label']
   #     score = formatted_response['documentSentiment']['score']
   # # If the response status code is 500, set label and score to None
    #elif response.status_code == 500:
    #    label = None
    #    score = None
#return {"label" : label, "score": score}