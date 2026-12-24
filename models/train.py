import mlflow
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense
from tensorflow.keras.utils import pad_sequences, to_categorical, set_random_seed
from tensorflow.keras.callbacks import EarlyStopping
from dataset import splits, window, vocab_size, make_input_sequences

set_random_seed(42)


def make_xy(split, how_many):
    normal = splits[(splits.split == split) & (splits.Label == "Normal")]
    blocks = normal.sample(min(how_many, len(normal)), random_state=42).BlockId

    input_sequences = []
    for block in blocks:
        input_sequences += make_input_sequences(block)

    padded = pad_sequences(input_sequences, maxlen=window + 1, padding="pre")
    X = padded[:, :-1]
    y = to_categorical(padded[:, -1], num_classes=vocab_size)
    return X, y


X, y = make_xy("train", 5000)
X_val, y_val = make_xy("val", 1000)
print(X.shape, y.shape)

model = Sequential()
model.add(Embedding(vocab_size, 32))
model.add(LSTM(64))
model.add(Dense(vocab_size, activation="softmax"))
model.compile(loss="categorical_crossentropy", optimizer="adam", metrics=["accuracy"])

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.tensorflow.autolog(log_models=False)

stop = EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True)
model.fit(X, y, validation_data=(X_val, y_val), epochs=30, batch_size=128, callbacks=[stop])
model.save("models/lstm.keras")