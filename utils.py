import pandas as pd
from email.mime.text import MIMEText
from email import encoders
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
import smtplib
import datetime

# to take today date from system
today = datetime.datetime.today ()
tday = today.strftime ("%m-%d-%Y")
year = today.year

def email():
    username = "webscraper@mdbmail.com"
    password = "M$Baby%9KTC!"
    mail_from = username
    # mail_to = 'mailto:ataslagyan@mdbmail.com, ,mailto:qraza8570@gmail.com, mailto:drivera@mdbmail.com'
    mail_to = "maazirfan.786@gmail.com, drivera@mdbmail.com"
    mail_bcc = 'qraza8570@gmail.com, abdulmoeednasir@gmail.com'  # Recommended for mass emails
    mail_subject = "Today's Insights for MDB Competitor Pricing"

    mimemsg = MIMEMultipart('alternative')
    mimemsg['From'] = mail_from
    # mimemsg['To'] = mail_to
    mimemsg['bcc'] = mail_bcc
    mimemsg['Subject'] = mail_subject
    filename = "03-17-2023prices for MDB Amazon Competitor.xlsx"  # In same directory as script

    # Open PDF file in binary mode
    with open(filename, "rb") as attachment:
        # Add file as application/octet-stream
        # Email client can usually download this automatically as attachment
        part = MIMEBase("application", "octet-stream")
        part.set_payload(attachment.read())

    # Encode file in ASCII characters to send by email
    encoders.encode_base64(part)

    # Add header as key/value pair to attachment part
    part.add_header(
        "Content-Disposition",
        f"attachment; filename= {filename}",
    )

    html = """<html> 
                <head>
                  <title>Dear concern</title>

                </head>
                <body>               
                <img src="https://static.wixstatic.com/media/342a16_f2042fa5d379401c9672349153b497bf~mv2.png/v1/crop/x_0,y_42,w_1080,h_997/fill/w_143,h_132,al_c,q_85,usm_0.66_1.00_0.01,enc_auto/2022%20MDB%20Co_%20Logo%20Tweak-01.png">


                <p> Dear MDB Team, <br>
                 Here are the insights of MDB product pricing w.r.t Amazon listing. <br>
                 Following are the stats for todays scraped data along with excel file as attachment. Have a look:

                    <p style="font-family:verdana; font-size:1.87empx; color:#1F497D;" >
                                <br>  Regards,<br/>
                        Kavtech © {}
                        <br/>
                        <span style="font-family:verdana; font-size:1.0em; color:#FF0000;"> 
                        </span>
                    </p>
                </body>
            </html>
            """.format(year)

    # part1 = MIMEText(html, 'html')

    # mimemsg.attach(part1)

    # Turn these into plain/html MIMEText objects

    part1 = MIMEText(html, "html")

    # Add HTML/plain-text parts to MIMEMultipart message
    # The email client will try to render the last part first
    mimemsg.attach(part1)

    # Add attachment to message and convert message to string
    mimemsg.attach(part)

    connection = smtplib.SMTP(host='smtp.office365.com', port=587)
    connection.starttls()
    connection.login(username, password)
    connection.send_message(mimemsg)
    connection.quit()