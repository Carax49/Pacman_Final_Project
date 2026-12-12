from torch import no_grad
from torch.utils.data import DataLoader


"""
Functions you should use.
Please avoid importing any other functions or modules.
Your code will not pass if the gradescope autograder detects any changed imports
"""
from torch import optim, tensor
from losses import regression_loss, digitclassifier_loss, languageid_loss, digitconvolution_Loss
from torch import movedim


"""
##################
### QUESTION 1 ###
##################
"""


def train_perceptron(model, dataset):
    """
    Train the perceptron until convergence.
    You can iterate through DataLoader in order to 
    retrieve all the batches you need to train on.

    Each sample in the dataloader is in the form {'x': features, 'label': label} where label
    is the item we need to predict based off of its features.
    """
    with no_grad():
        dataloader = DataLoader(dataset, batch_size=1, shuffle=True)
        weights = model.get_weights()

        while True:
            mistakes = 0
            for sample in dataloader:
                features = sample["x"]
                label = sample["label"].item()
                prediction = model.get_prediction(features)

                if prediction != label:
                    # Khi đoán sai, cập nhật theo quy tắc w ← w + yx.
                    weights.add_(label * features)
                    mistakes += 1

            # Một lượt duyệt không có lỗi nghĩa là đã phân loại đúng mọi mẫu.
            if mistakes == 0:
                return


def train_regression(model, dataset):
    """
    Trains the model.

    In order to create batches, create a DataLoader object and pass in `dataset` as well as your required 
    batch size. You can look at PerceptronModel as a guideline for how you should implement the DataLoader

    Each sample in the dataloader object will be in the form {'x': features, 'label': label} where label
    is the item we need to predict based off of its features.

    Inputs:
        model: Pytorch model to use
        dataset: a PyTorch dataset object containing data to be trained on
        
    """
    model.train()
    batch_size = 25
    learning_rate = 0.003
    max_epochs = 500
    target_loss = 0.005
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    for epoch in range(1, max_epochs + 1):
        for batch in dataloader:
            inputs = batch["x"]
            targets = batch["label"]

            # Xóa gradient cũ, tính dự đoán và dùng sai số để cập nhật trọng số.
            optimizer.zero_grad()
            predictions = model(inputs)
            loss = regression_loss(predictions, targets)
            loss.backward()
            optimizer.step()

        if epoch % 5 != 0:
            continue

        # Đo MSE với cùng một bộ trọng số sau khi hoàn thành lượt huấn luyện.
        with no_grad():
            total_squared_error = 0.0
            sample_count = 0
            for batch in dataloader:
                predictions = model(batch["x"])
                targets = batch["label"]
                batch_count = targets.shape[0]
                batch_loss = regression_loss(predictions, targets).item()
                total_squared_error += batch_loss * batch_count
                sample_count += batch_count

        mean_loss = total_squared_error / sample_count
        if mean_loss <= target_loss:
            return


def train_digitclassifier(model, dataset):
    """
    Trains the model.
    """
    dataloader = DataLoader(dataset, batch_size=120, shuffle=True)
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    for epoch in range(12):
        model.train()
        for batch in dataloader:
            optimizer.zero_grad()
            logits = model(batch["x"])
            loss = digitclassifier_loss(logits, batch["label"])
            loss.backward()
            optimizer.step()

        model.eval()
        with no_grad():
            if dataset.get_validation_accuracy() >= 0.98:
                break


def train_languageid(model, dataset):
    """
    Trains the model.

    Note that when you iterate through dataloader, each batch will returned as its own vector in the form
    (batch_size x length of word x self.num_chars). However, in order to run multiple samples at the same time,
    get_loss() and run() expect each batch to be in the form (length of word x batch_size x self.num_chars), meaning
    that you need to switch the first two dimensions of every batch. This can be done with the movedim() function 
    as follows:

    movedim(input_vector, initial_dimension_position, final_dimension_position)

    For more information, look at the pytorch documentation of torch.movedim()
    """
    model.train()
    batch_size = 32
    learning_rate = 0.002
    max_epochs = 20
    target_accuracy = 0.86
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    for epoch in range(max_epochs):
        for batch in dataloader:
            # (batch x độ dài từ x số ký tự) -> (độ dài từ x batch x số ký tự)
            inputs = movedim(batch["x"], 0, 1)
            targets = batch["label"]

            optimizer.zero_grad()
            loss = languageid_loss(model(inputs), targets)
            loss.backward()
            optimizer.step()

        # Dừng sớm khi độ chính xác đã vượt ngưỡng an toàn (đề yêu cầu 81%).
        with no_grad():
            accuracy = dataset.get_validation_accuracy()
        if accuracy >= target_accuracy:
            return



def Train_DigitConvolution(model, dataset):
    """
    Trains the model.
    """
    model.train()
    dataloader = DataLoader(dataset, batch_size=32, shuffle=True)
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    for epoch in range(10):
        for batch in dataloader:
            optimizer.zero_grad()
            logits = model(batch["x"])
            loss = digitconvolution_Loss(logits, batch["label"])
            loss.backward()
            optimizer.step()

    model.eval()
