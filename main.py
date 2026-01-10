import numpy as np
import tensorflow as tf
from tensorflow.keras.datasets import imdb
from tensorflow.keras.preprocessing import sequence
from tensorflow.keras.models import load_model
from tensorflow.keras.layers import SimpleRNN
import streamlit as st


class CompatibleSimpleRNN(SimpleRNN):
    def __init__(self, time_major=False, **kwargs):
        
        super().__init__(**kwargs)

word_index = imdb.get_word_index()
reverse_word_index = {value: key for key, value in word_index.items()}

try:
    model = load_model(
        'simple_rnn_imdb.h5', 
        custom_objects={'SimpleRNN': CompatibleSimpleRNN}
    )
except Exception as e:
    st.error(f"Error loading model: {e}")
    st.stop()

# Helper function to decode reviews (for debugging/display)
def decoded_review(encoded_review):
    return ' '.join([reverse_word_index.get(i - 3, '?') for i in encoded_review])

# Function for preprocessing
def preprocess_text(text):
    words = text.lower().split()
    # 2 is the index for unknown words, +3 handles the reserved indices (padding, start, etc)
    encoded_review = [word_index.get(word, 2) + 3 for word in words]
    padded_review = sequence.pad_sequences([encoded_review], maxlen=500)
    return padded_review

# Streamlit app
st.title("Movie Review Sentiment Analysis")
st.write("Enter a movie review to classify it as positive or negative.")

# User input
user_input = st.text_area('Movie Review')

if st.button('Classify'):
    if not user_input.strip():
        st.warning("Please enter a movie review.")
    else:
        # Preprocess
        preprocess_input = preprocess_text(user_input)

        # Make Prediction
        prediction = model.predict(preprocess_input)
        score = prediction[0][0]
        
        # Determine sentiment
        sentiment = 'Positive' if score > 0.5 else 'Negative'

        # Displaying the output
        st.write(f'**Sentiment:** {sentiment}')
        st.write(f'**Prediction Score:** {score:.4f}')
else:
    st.write('Waiting for input...')