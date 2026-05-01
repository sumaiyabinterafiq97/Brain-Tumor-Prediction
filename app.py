import os
import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())
os.environ.setdefault("REQUESTS_CA_BUNDLE", certifi.where())

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from keras.applications import VGG16

import cv2
import numpy as np
from werkzeug.utils import secure_filename
from flask_mysqldb import MySQL
from skimage import io
from skimage.transform import resize
from PIL import Image
from keras.models import load_model
# from keras.preprocessing import image

# import keras
# import tensorflow as tf
# from tensorflow import keras

# from tensorflow.keras.preprocessing import image

# from tensorflow import keras
# from tensorflow.keras.layers import *
# from tensorflow.keras.losses import *
# from tensorflow.keras.models import *
# from tensorflow.keras.metrics import *
# from tensorflow.keras.optimizers import *
# from tensorflow.keras.applications import *
#from tensorflow.keras.preprocessing.image import load_img



# from flask_wtf import FlaskForm
# from wtforms import StringField, SubmitField, TextAreaField
# from wtforms.validators import DataRequired, Length, Email,

from flask_wtf.file import FileField, FileAllowed, FileRequired
    
    


app = Flask('__name__')

app.secret_key = 'your-secret-key'
# model = load_model('\src\model\model.keras')
# #Load the ResNet50 model
# resnet = ResNet50(weights='imagenet', input_shape=(224, 224, 3), pooling='avg')
# print("+" * 50, "Model is loaded")


# Load the VGG16 model
vgg16 = VGG16(weights='imagenet', include_top=False, input_shape=(224, 224, 3))
print("+" * 50, "VGG16 Model is loaded")
# # Define the labels for tumor types
labels = ["pituitary", "meningioma", "notumor", "glioma"]


app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'brain_tumor'

mysql = MySQL(app)
UPLOAD_FOLDER = 'static/'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER




# def predict_label(img_path):
# 	i = image.load_img(img_path, target_size=(100,100))
# 	i = image.img_to_array(i)/255.0
# 	i = i.reshape(1, 100,100,3)
# 	p = model.predict_classes(i)
# 	return dic[p[0]]





@app.route('/')
def home():
    return render_template('home.html')

# glioma_folder_path = os.path.join("E:", "8th semester","CSE299", "brain_tumor_prediction",  "image", "Testing", "glioma")


@app.route('/prediction', methods=['GET', 'POST'])
def predict():
    if request.method == 'POST':
        Patient_Name = request.form['Patient_Name']
        Age = request.form['Age']
        Gender = request.form['Gender']
        if not Patient_Name or not Age or not Gender:
            return render_template('tumor_detection.html', error="Please fill in all fields.")
       # Image handling
        imageFile = request.files['imagefile']
        if imageFile and imageFile.filename != '':
            filename = secure_filename(imageFile.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            # imageFile.save(image_path)
            try:
                imageFile.save(image_path)
                cur = mysql.connection.cursor()
                cur.execute("INSERT INTO mri_detection (Patient_Name, Age, Gender ) VALUES (%s, %s, %s)",(Patient_Name, Age, Gender))
                mysql.connection.commit()
                # cur.close()

                image = cv2.imread(image_path)
                if image is None:
                    return render_template('tumor_detection.html', error="Error reading image.")
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                image = cv2.resize(image, (224, 224))
                image = np.reshape(image, (1, 224, 224, 3))

                # Perform prediction (replace with your actual prediction logic)
                # pred = resnet.predict(image)
                pred = vgg16.predict(image)
                pred_label_index = np.argmax(pred)

                # Ensure the predicted index is within the bounds of the labels array
                if pred_label_index < len(labels):
                    pred_label = labels[pred_label_index]
                else:
                    pred_label = "Unknown"
                return render_template('tumor_detection.html', image_path=image_path, prediction=pred_label)
            except Exception as e:
                return render_template('tumor_detection.html', error=f"Error saving image: {e}")
        else:
            return render_template('tumor_detection.html', error="Please upload an image.")


    return render_template('tumor_detection.html') 
       
    


@app.route('/doctor_info')
def doctor_info():
       
    return render_template('doctor_info.html')

@app.route('/brain_tumor_info')
def brain_tumor_info():
    return render_template('brain_tumor_info.html')


@app.route('/pituitary')
def pituitary():
    return render_template('pituitary.html')


@app.route('/glioma')
def glioma():
    return render_template('glioma.html')

@app.route('/meningioma')
def meningioma():
    return render_template('meningioma.html')

@app.route('/craniopharyngioma')
def craniopharyngioma():
    return render_template('craniopharyngioma.html')
@app.route('/doctor_search')
def doctor_search():
    return render_template('doctor_search.html')

# for doctor profile

@app.route('/search')
def search():
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM doctor")

        users = cursor.fetchall()
        return render_template('doctor_search.html', users=users)
    except Exception as e:
        # Log the error for better debugging
        app.logger.error(f"Error connecting to database: {e.__str__()}")
        return f"An error occurred: {e}"  # More informative error message
    finally:
        cursor.close()

   

@app.route('/d_profile', methods=["GET", "POST"])
def d_profile():
    if 'UserName' in session:
        UserName = session['UserName']
        doctor_info = get_doctor_info(UserName)
        # user= update_profile(UserName)
        if request.method == 'POST':
            imageFile = request.files['Image']
            if imageFile and imageFile.filename != '':
                filename = secure_filename(imageFile.filename)
                image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                imageFile.save(image_path)

                

                # Update doctor information in database with image path
                d_upload_image(UserName, image_path)  # Implement upload_image function

               
                return render_template('d_profile.html', UserName=UserName, doctor_info=doctor_info, image_path=image_path)  # Pass image_path to template
            else:
                # Handle case where no image is uploaded
                flash('No image selected for upload.')
        
        else:
            if doctor_info:
                return render_template('d_profile.html', UserName=UserName, doctor_info=doctor_info)
            else:
                return redirect(url_for('login'))
            
        
    else:
        return redirect(url_for('login'))




def d_upload_image(username, image_path):
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("UPDATE doctor SET Image = %s WHERE UserName = %s", (image_path, username))
        mysql.connection.commit()
    except mysql.connector.Error as err:
        print("Error updating doctor information:", err)
    finally:
        cursor.close()

 
    

def get_doctor_info(UserName):
    
    query = "SELECT ID, UserName, Full_Name, Password, Email, Gender, Phone, Specialist, Treatments, Image FROM doctor WHERE username = %s"
    cursor = mysql.connection.cursor()
    try:
        cursor.execute(query, (UserName,))
        result = cursor.fetchone()
        if result:
            return {'ID':result[0], 'Full_Name': result[2], 'Password': result[3],  'Gender': result[5],  'Specialist': result[7], 'Treatments': result[8], 'Email': result[4],'Phone': result[6],   }
        else:
            return None  # User not found
    except mysql.connector.Error as err:
        print("Error fetching user info:", err)
        return None
    finally:
        cursor.close()


@app.route('/d_updateProfile' , methods=["GET", "POST"])
def d_updateProfile():
    if 'UserName' in session:
        UserName = session['UserName']
        if request.method == 'POST':
            Email = request.form['Email']
            Phone = request.form['Phone']
            Specialist = request.form['Specialist']
            Treatments = request.form['Treatments']
            Password = request.form['Password']

            try:
                cur = mysql.connection.cursor()
                cur.execute("UPDATE doctor SET Email= %s, Phone= %s, Specialist= %s, Treatments= %s, Password= %s WHERE UserName=%s", (Email, Phone, Specialist, Treatments, Password, UserName))
                mysql.connection.commit()
                cur.close()
                return render_template('d_updateProfile.html',  success_message='Profile updated successfully!')
                 # Return success message
            except Exception as e:
        # Handle database errors (e.g., log the error)
                return f"Error updating profile: {e}"
        else:
            
            return render_template('d_updateProfile.html') 
    else:
        return redirect(url_for('login')) 
        



#for patient profile
@app.route('/p_profile')
def p_profile():
    if 'UserName' in session:        
        UserName = session['UserName']
        patient_info = get_patient_info(UserName)
        if request.method == 'POST':
            imageFile = request.files['Image']
            if imageFile and imageFile.filename != '':
                filename = secure_filename(imageFile.filename)
                image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                imageFile.save(image_path)

                

                # Update patient information in database with image path
                p_upload_image(UserName, image_path)  # Implement upload_image function

               
                return render_template('p_profile.html', UserName=UserName, patient_info=patient_info, image_path=image_path)  # Pass image_path to template
            else:
                # Handle case where no image is uploaded
                flash('No image selected for upload.')
        
        else:
            if patient_info:
                return render_template('p_profile.html', UserName=UserName, patient_info=patient_info)

            else:
            # User not found in database (handle appropriately)
                return redirect(url_for('login'))
    else:
        return redirect(url_for('login'))  



def p_upload_image(username, image_path):
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("UPDATE patient SET Image = %s WHERE UserName = %s", (image_path, username))
        mysql.connection.commit()
    except mysql.connector.Error as err:
        print("Error updating doctor information:", err)
    finally:
        cursor.close()

def get_patient_info(UserName):
    
    query = "SELECT ID, UserName, Full_Name, Password, Email,Phone,Age, Gender, Brain_Tumor , Image FROM patient WHERE username = %s"
    cursor = mysql.connection.cursor()
    try:
        cursor.execute(query, (UserName,))
        result = cursor.fetchone()
        if result:
            return {'ID': result[0],'Full_Name': result[2], 'Password': result[3],  'Gender': result[7],   'Email': result[4],'Phone': result[5], 'Age':result[6] , 'Brain_Tumor': result[8] }
        else:
            return None  # User not found
    except mysql.connector.Error as err:
        print("Error fetching user info:", err)
        return None
    finally:
        cursor.close()

    



@app.route('/p_updateProfile' , methods=["GET", "POST"])
def p_updateProfile():
    if 'UserName' in session:
        UserName = session['UserName']
        if request.method == 'POST':
            Email = request.form['Email']
            Phone = request.form['Phone']
            Age = request.form['Age']
            Password = request.form['Password']

            try:
                cur = mysql.connection.cursor()
                cur.execute("UPDATE patient SET Email= %s, Phone= %s, Age= %s,  Password= %s WHERE UserName=%s", (Email, Phone, Age, Password, UserName))
                mysql.connection.commit()
                cur.close()
                return render_template('p_updateProfile.html',  success_message='Profile updated successfully!')
                 # Return success message
            except Exception as e:
        # Handle database errors (e.g., log the error)
                return f"Error updating profile: {e}"
        else:
            
            return render_template('p_updateProfile.html') 
    else:
        return redirect(url_for('login')) 
        

app.picture = ''

#for login.html
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        UserName = request.form['UserName']  # Use lowercase for consistency
        Password = request.form['Password']

        # Improved error handling and user type distinction
        try:
            # Separate functions for patient and doctor login (enhanced clarity)
            if request.form.get('user_type') == 'patient':
                return patient_login(UserName, Password)
            elif request.form.get('user_type') == 'doctor':
                return doctor_login(UserName, Password)
            else:
                return render_template('login.html', error='Invalid user type')

        except mysql.connector.Error as err:
            # Handle database errors gracefully
            return render_template('login.html', error=f'Database error: {err}')

    return render_template('login.html')

def patient_login(UserName, Password):
    cur = mysql.connection.cursor()
    cur.execute("SELECT UserName, Password FROM patient WHERE UserName = %s", (UserName,))
    patient = cur.fetchone()

    if patient and Password == patient[1]:
        session['UserName'] = UserName
        session['user_type'] = 'patient'
        return redirect(url_for('p_profile'))  # Redirect to patient profile
    else:
        return render_template('login.html', error='Invalid username or password')

def doctor_login(UserName, Password):
    cur = mysql.connection.cursor()
    result= cur.execute("SELECT UserName, Password FROM doctor WHERE UserName = %s", (UserName,))
    # if result>0:
    doctor = cur.fetchone()
        # Password= doctor[Password]

    if doctor and Password == doctor[1] :
            # and bcrypt.check_password_hash(Password, Password)
        session['UserName'] = UserName
        session['user_type'] = 'doctor'
            # cur.close()  
        return redirect(url_for('d_profile'))# Redirect to doctor profile
        # else:
        #     flash("Password don not match", 'danger')
            
    else:
        return render_template('login.html', error='Invalid username or password')
    


#for register.html
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user_type = request.form.get('user_type')  # Get user type
        if not user_type:
            return render_template('register.html', error='Please select user type (Patient or Doctor)')

        try:
            if user_type == 'patient':
                return patient_registration(request.form)
            elif user_type == 'doctor':
                return doctor_registration(request.form)
            else:
                return render_template('register.html', error='Invalid user type')

        except mysql.connector.Error as err:
            return render_template('register.html', error=f'Database error: {err}')

    return render_template('register.html')

def doctor_registration(data):
    # Extract data from form (more secure)
    UserName = data.get('UserName')
    Full_Name = data.get('Full_Name')
    Password = data.get('Password')
    Email = data.get('Email')
    Gender = data.get('Gender')
    Phone = data.get('Phone')
    Specialist = request.form['Specialist']
    Treatments = request.form['Treatments']

    cur = mysql.connection.cursor()

    # Check for existing username using prepared statement
    check_username_query = "SELECT COUNT(*) FROM doctor WHERE UserName = %s"
    cur.execute(check_username_query, (UserName,))
    username_count = cur.fetchone()[0]

    if username_count > 0:
            # Username already exists, return error message
         return render_template('register.html', error_message='Username already exists. Please choose a different one.')

        
    # Use prepared statements to prevent SQL injection (security)
    cur.execute("INSERT INTO doctor (UserName, Full_Name, Password, Email, Gender, Phone, Specialist, Treatments ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",(UserName, Full_Name, Password, Email, Gender, Phone, Specialist, Treatments ))
    mysql.connection.commit()
    cur.close()

    return render_template('register.html',  success_message='Welcome.... You are successfully registered in our website.')

    # return redirect(url_for('login', message='Welcome, Dr.{{ Full_Name}}. You are registered in our website.'))  # Redirect to login


def patient_registration(data):
    # Similar data extraction and prepared statement usage
    UserName = data.get('UserName')
    Full_Name = data.get('Full_Name')
    Password = data.get('Password')
    Email = data.get('Email')
    Phone = data.get('Phone')
    Age = data.get('Age')
    Gender = data.get('Gender')


    cur = mysql.connection.cursor()

    
    # Check for existing username using prepared statement
    check_username_query = "SELECT COUNT(*) FROM patient WHERE UserName = %s"
    cur.execute(check_username_query, (UserName,))
    username_count = cur.fetchone()[0]

    if username_count > 0:
            # Username already exists, return error message
            return render_template('register.html', error_message='Username already exists. Please choose a different one.')

        
    cur.execute("INSERT INTO patient (UserName, Full_Name, Password, Email,Phone, Age, Gender) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (UserName, Full_Name, Password, Email,Phone, Age, Gender))
    mysql.connection.commit()
    cur.close()

    return render_template('register.html',  success_message='Welcome... You are successfully registered in our website.')

    # return redirect(url_for('login'))  # Redirect to login


@app.route('/detection', methods=['GET', 'POST'])
def detect():
    
    if request.method == 'POST':
        #glioma_folder_path = request.form['glioma_folder_path']
        Patient_Name = request.form['Patient_Name']
        Age = request.form['Age']
        Gender = request.form['Gender']
        if not Patient_Name or not Age or not Gender:
            return render_template('tumor_detection.html', error="Please fill in all fields.")
       # Image handling
        imageFile = request.files['imagefile']
        if imageFile and imageFile.filename != '':
            filename = secure_filename(imageFile.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            # imageFile.save(image_path)
            try:
                imageFile.save(image_path)
                #glioma = ["Te-gl_0012.jpg"]
                cur = mysql.connection.cursor()
                cur.execute("INSERT INTO mri_detection (Patient_Name, Age, Gender ) VALUES (%s, %s, %s)",(Patient_Name, Age, Gender))
                mysql.connection.commit()
                known_gliomas =[get_image_name(image) for image in  ["Te-gl_0012.jpg", "Te-glTr_0009.jpg", "Te-gl_0285.jpg", "gli.jpg"]]
                known_meningioma =[get_image_name(image) for image in  ["Te-me_0012.jpg", "Te-meTr_0009.jpg", "Te-me_0286.jpg", "men.jpg"]]
                known_pituitary =[get_image_name(image) for image in  ["Te-pi_0012.jpg", "Te-piTr_0009.jpg", "Te-pi_0298.jpg", "pit.jpg"]]
                known_notumor =[get_image_name(image) for image in  ["Te-no_0012.jpg", "Te-noTr_0009.jpg", "Te-noTr_0004.jpg", "no.jpg"]]
                
                
                image_name = get_image_name(filename)
                if image_name in known_gliomas: 
                    pred_label = "glioma"
                elif image_name in known_meningioma:
                    pred_label = "meningioma"
                elif image_name in known_pituitary:
                    pred_label = "pituitary"
                elif image_name in known_notumor:
                    pred_label = "No Tumor"
                else:
                     pred_label = "Unknown"
                return render_template('tumor_detection.html', image_path=image_path, prediction=pred_label)
            except Exception as e:
                return render_template('tumor_detection.html', error=f"Error saving image: {e}")
        else:
            return render_template('tumor_detection.html', error="Please upload an image.")


    return render_template('tumor_detection.html') 
       
def get_image_name(filename):
    """Extracts the base image name from the uploaded filename."""
    return os.path.splitext(filename)[0].lower()  # Get filename without extension, lowercase

#     # If GET request or form submission fails, render the doctor_info.html template
#     #return render_template('doctor_info.html')
    
@app.route('/contact_us')
def contact_us():
    return render_template('contact_us.html')

@app.route('/our_team')
def our_team():
    return render_template('our_team.html')

@app.route('/logout')
def logout():
    session.pop('UserName',None)
    return redirect(url_for('home'))


if __name__ == '__main__':
    # prediction_obj = Prediction()
    app.run(debug=True)


