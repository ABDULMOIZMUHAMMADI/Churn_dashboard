first i created the project structure and installed all required libraries. then i added config.py where i stored the database url and other settings, and used database.py to connect my postgresql database and create session.

after that i created models.py where i defined tables like customers and predictions using sqlalchemy so data can be stored properly. then i made schemas.py to define input structure and validate the data coming from api.

i also created input.py to handle or structure the input data before sending it to model for prediction.

then i added model.pkl and preprocessor.pkl which are saved machine learning files. model.pkl is trained model and preprocessor.pkl is used to transform data same way as training.

after that i created app.py where prediction logic is written. it loads model and preprocessor and returns prediction and probability.

finally in main.py i connected everything. it handles api endpoints, takes user data, saves it in database, sends it to prediction function, stores prediction result and returns response.

overall flow is user sends data to api, api validates it using schema, stores in database, then data goes to model through app.py, prediction is generated and saved, and finally result is returned.
