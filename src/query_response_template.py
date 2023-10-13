QUERY_RESPONSE_TEMPLATE = {
    ##### Ineligible
    "RJCT": {
        "Ineligible": "Dear <<Beneficiary Name>>, you have been marked as ineligible on <<Ineligibility Date>> because <<Ineligibility Reason>>. If you are not satisfied with the ineligibility reason, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>>, or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        # Institutional Land holder
        "Institutional Land holder": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as an institutional land holder. As per the PM Kisan guidelines, institutional land holders are not eligible to avail the benefits of PM Kisan.",

        # Former Constitutional Post Holder
        "Former Constitutional Post Holder": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as an Former Constitutional Post Holder. As per the PM Kisan guidelines, Former Constitutional Post Holder are not eligible to avail the benefits of PM Kisan.",

        # Constitutional Position Holder
        "Constitutional Position Holder": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as an Constitutional Position Holder. As per the PM Kisan guidelines, Constitutional Position Holder are not eligible to avail the benefits of PM Kisan.",

        # Employees of State/Central/Local Bodies/PSU
        "Employees of State/Central/Local Bodies/PSU": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as an Employees of State/Central/Local Bodies/PSU. As per the PM Kisan guidelines, Employees of State/Central/Local Bodies/PSU are not eligible to avail the benefits of PM Kisan.",

        # Superannuated/Retired Pensioner
        "Superannuated/Retired Pensioner": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as an Superannuated/Retired Pensioner. As per the PM Kisan guidelines, Superannuated/Retired Pensioners are not eligible to avail the benefits of PM Kisan.",

        # Registered Professional
        "Registered Professional": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as an Registered Professional. As per the PM Kisan guidelines, Registered Professionals are not eligible to avail the benefits of PM Kisan.",

        # NRI
        "NRI": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as an NRI. As per the PM Kisan guidelines, NRIs are not eligible to avail the benefits of PM Kisan.",

        # Beneficiary does not belongs to our state
        "Beneficiary does not belongs to our state": "Dear <<Beneficiary Name>>, your payment has not been issued as it has been found that you do not belong to the State where you own the land. To avail the benefits of PM Kisan, request you to kindly visit the nearest district/block office and update the land details of the State from where you have registered.",

        # Land Ownership does not stand in his/her name
        "Land Ownership does not stand in his/her name": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as the land ownership does not stand in his/her name. As per the PM Kisan guidelines, only agricultural land owners can avail the benefits of PM Kisan.",

        # Head of the family already receives the benefit of the scheme
        "Head of the family already receives the benefit of the scheme": "Dear <<Beneficiary Name>>, your payment has been stopped as you have been marked as Ineligible. It has been identified that the head of your family already receives the benefit of the scheme, which makes you ineligible to receive further benefits under the same scheme.",

        # Farmer got land less
        "Farmer got land less": "Dear <<Beneficiary Name>>, your payment has been stopped as you have been deemed ineligible for the PM Kisan scheme benefit. You have been identified as a farmer who got land less, which renders you ineligible for the scheme.",

        # Land use other than agriculture
        "Land use other than agriculture": "Dear <<Beneficiary Name>>, you have not received your payment as it has been found that your Land is not being used for agriculture. As per the PM Kisan guidelines, only agricultural land owners can avail the benefits of PM Kisan.",

        # Untraceable Beneficiary
        "Untraceable Beneficiary": "Dear <<Beneficiary Name>>, you have not received your payment as you have been marked as untraceable. To continue receiving PM Kisan benefits you are requested to kindly visit your nearest district/block office.",

        # Underage
        "Underage": "Dear <<Beneficiary Name>>, you have not received your payment as you are underage. To avail the benefits under PM Kisan you are requested to register after attaining the age of 18.",

        # Land Owner After 01-02-2019
        "Land Owner After 01-02-2019": "Dear <<Beneficiary Name>>, you have not received your payment as you have become the owner of the land after 01-02-2019. As per the PM Kisan guidelines, agricultural land owners after 01-02-2019 are not eligible to avail the benefits of PM Kisan.",

        # Beneficiary became dead now, close the account
        "Dead": "Dear <<Beneficiary Name>>, you are requested to kindly visit the officer at <<Office Address>> with death certificate of the deceased beneficiary and request the officer to close the account of the beneficiary. Alternatively, you can surrender your PM Kisan benefit by visiting https://pmkisan.gov.in/pmkisanbenefitsurrender.aspx.",
    },

    
    # Eligible
    "ACCP": {
        ##### Does not fultil mandatory requirements # TODO: Need to add templates based on the MISSING information from DB
        "Does not fulfil mandatory requirements": "Dear <<Beneficiary Name>>, your <<Missing Mandatory Requirements>>. Please complete it at the earliest to start receiving your due installments.",


        ##### Marked as
        # Income Tax payer
        "Income Tax Payee": "Dear <<Beneficiary Name>>, your payment has been stopped as you have been identified as a taxpayer. According to the guidelines of the PM Kisan scheme, individuals who are income tax payees are ineligible to avail the benefits of the scheme.",

        # Inactive
        "Marked as inactive": "Dear <<Beneficiary Name>>, your are marked as inactive due to <<Inactive Reason>>. If you are not satisfied with the reason, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",


        ##### Payment
        # Payment pending
        "Payment pending at <<district/state/block>> level": "Dear <<Beneficiary Name>>, your payment is pending at the <<district/state/block>> level. Your payment will be paid once your application is approved by the <<district/state/block>> officer. If you are not satisfied, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        "Payment pending due to inactive status": "Dear <<Beneficiary Name>>, kindly check KYS (Know Your Status) module in Farmer’s Corner at https://pmkisan.gov.in/BeneficiaryStatus_New.aspx. Please link your aadhaar with your active bank account from your nearest bank branch and enable it for DBT.",

        
        # Payment issue and failure
        "Payment credited to wrong aadhar number": "Dear <<Beneficiary Name>>, you can check your status using Know Your Status (KYS) module at https://pmkisan.gov.in/BeneficiaryStatus_New.aspx. Currently Payment is credited to Aadhar seeded bank account. If amount is not credited in your account , please visit your bank and correct the Aadhar seeding.",

        # Payment failure
        "Payment failure": "Dear <<Beneficiary Name>>, your transaction has failed due to <<reason>>. Please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        # Insufficient funds
        "Insufficient funds": "Dear <<Beneficiary Name>>, your payment will be processed soon.",

        # Bank account closed, blocked, or frozen
        "Bank account closed, blocked, or frozen": "Dear <<Beneficiary Name>>, as per our records your bank account has been either closed, blocked, or frozen by the bank. Hence, the benefits could not be released. Please link your aadhaar with your active bank account from your nearest bank branch and enable it for DBT.",

        # Account closed
        "Bank account closed": "Dear <<Beneficiary Name>>, as per our records your bank account has been closed by bank. Hence, the benefits could not be released. Please link your aadhaar with your active bank account from your nearest bank branch and enable it for DBT.",

        
        # Payment status
        "Payment status not known": "Dear <<Beneficiary Name>>, you can check your status using Know Your Status (KYS) module at https://pmkisan.gov.in/BeneficiaryStatus_New.aspx.",

        "Didn't receive payment but status shows payment processed": "Dear <<Beneficiary Name>>, you can check your status using Know Your Status (KYS) module at https://pmkisan.gov.in/BeneficiaryStatus_New.aspx. If you are not satisfied with the status, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        "Next installment payment information": "Dear <<Beneficiary Name>>, to know the next installment payment information request you to kindly keep visiting the PM Kisan portal.",

        
        # Payment stopped
        "Payment Stopped": "Dear <<Beneficiary Name>>, your payment has been stopped due to <<Stop Payment Reason>>. If you are not satisfied with the stop payment reason, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        "Marked as stop payment": "Dear <<Beneficiary Name>>, your bank account linked with aadhaar is closed. You are required to seed your aadhaar with an active bank account and make sure your account is enabled for DBT to get regular benefit of PM Kisan scheme.",

        "Internal stopped by State Department": "Dear <<Beneficiary Name>>, you have not received your payment as your payment has been stopped by the State Nodal Officer. To resolve your issues please contact the District/Block nodal officer.",

        
        # Benefit Surrendered
        "Benefit Surrendered": "Dear <<Beneficiary Name>>, your payment has been stopped as you have surrendered your benefit.",


        ##### Profile correction related templates
        # Mobile number correction
        "Mobile number correction": "Dear <<Beneficiary Name>>, you can update your mobile number by visiting the https://pmkisan.gov.in/SearchSelfRegisterfarmerDetailsnew.aspx on the PM Kisan portal.",

        
        # Incorrect aadhar details
        "Incorrect aadhar details": "Dear <<Beneficiary Name>>, to receive the benefits under PM Kisan, you can correct your Aadhar number using the <<Aadhar number Correction Module Link>>. In case of any issue in the above link, you can visit the nearest bank branch and ensure that your aadhaar number is linked with your Bank Account. But if you are from Assam, Meghalaya, or Jammu & Kashmir, you are requested to correct your aadhaar number by using “Edit aadhaar” functionality on the PM Kisan portal and complete your KYC by visiting https://exlink.pmkisan.gov.in/aadharekyc.aspx.",

        
        # Bank account not linked with aadhaar
        "Bank account not linked with aadhaar": "Dear <<Beneficiary Name>>, please ensure that your aadhaar is seeded with your active bank account. If not, kindly visit the nearest branch of your bank and link the aadhar. Please also ensure that it is enabled for receiving DBT.",


        # Account/UID not enabled for DBT, Aadhaar Number is not seeded in NPCI
        "Bank account not enabled for DBT": "Dear <<Beneficiary Name>>, please ensure that your aadhaar is seeded with your active bank account and is enabled for receiving DBT.",

        "UID not enabled for DBT": "Dear <<Beneficiary Name>>, you have not received your payment as your aadhaar number is not enabled for DBT. To receive the benefit under PM Kisan scheme, you are requested to visit your bank and enable DBT for your bank account number which is seeded with your aadhaar number.",

        "Aadhaar number not seeded in NPCI": "Dear <<Beneficiary Name>>, as per our records, your bank account is not linked with your aadhaar number. Therefore, benefits have not been released. Please link your aadhaar with your bank account from your nearest bank branch and enable it for DBT.",

        "UID disabled for DBT": "Dear <<Beneficiary Name>>, you have not received your payment as your aadhaar Number is not seeded with your bank account. To receive the benefit under PM Kisan scheme, you are requested to visit your bank and enable DBT for your bank account number which is seeded with your aadhaar number.",

        "UID cancelled by UIDAI": "Dear <<Beneficiary Name>>, you have not received your payment as your aadhaar Number has been cancelled by UIDAI. To receive the benefit under PM Kisan scheme, you are requested to visit your bank and link your bank account with your aadhaar number and enable DBT.",

        
        # Gender correction (request raised by the beneficiary)
        "Gender correction": "Dear <<Beneficiary Name>>, you can update your gender by visiting https://pmkisan.gov.in/EditAadharName_Pub.aspx available on the PM Kisan portal.",


        # Invalid Gender found from DB
        "Invalid gender": "Dear <<Beneficiary Name>>, you have not received your payment as your gender information is invalid in PM Kisan. You can rectify it by visiting https://pmkisan.gov.in/EditAadharName_Pub.aspx available on the PM Kisan portal.",

        
        # Name correction
        "Name correction": "Dear <<Beneficiary Name>>, you can update your name as per the aadhaar by visiting https://pmkisan.gov.in/EditAadharName_Pub.aspx.",

        
        # Required name correction due to failure of demo authentication for your aadhaar
        "Name correction required": "Dear <<Beneficiary Name>>, you have not received your payment as demo authentication for your aadhaar has failed. To avail the benefits under PM Kisan, you are requested to visit the https://pmkisan.gov.in/EditAadharName_Pub.aspx and correct your name.",

        
        # e-KYC correction
        "e-KYC correction": "Dear <<Beneficiary Name>>, kindly update your KYC by visiting https://exlink.pmkisan.gov.in/aadharekyc.aspx. Please ensure that your aadhaar number is linked with your bank account at your bank branch to receive the installments on time.",

        # DOB correction
        "DOB correction": "Dear <<Beneficiary Name>>, you can update your date of birth in PM Kisan by visiting https://pmkisan.gov.in/SearchSelfRegisterfarmerDetailsnew.aspx.",

        
        # Address correction
        "Address correction": "Dear <<Beneficiary Name>>, you can update your address details by visiting the nearest PM Kisan office.",

        
        # Social category correction
        "Social category correction": "Dear <<Beneficiary Name>>, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        # Beneficiary does not belong to panchayat
        "Does not belong to panchayat": "Dear <<Beneficiary Name>>, kindly provide account number / registration number, state, district, subDistrict. and check with List/RFT/FTO link.",


        ##### Verification pending
        # Farmer profile verification pending
        "Farmer profile verification pending": "Dear <<Beneficiary Name>>, you can check your status using Know Your Status (KYS) module at https://pmkisan.gov.in/BeneficiaryStatus_New.aspx. As per the status from our records, your verification is pending at <<State/District/Block>> level. Please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        
        # Land verification pending
        "Land verification pending": "Dear <<Beneficiary Name>>, please submit your land documents and update your land ownership details by visiting the PM Kisan officer at <<Office Address>>. For further assistant, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",


        #### Account revalidation
        "Account revalidation": "Dear <<Beneficiary Name>>, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",


        ##### PFMS
        "Record rejected by PFMS": "Dear <<Beneficiary Name>>, your record has been rejected by PFMS due to <<Reason>>. Please link your aadhaar no. with your active bank account and enable the account for DBT payment. If you have already done that, request you to wait for 7 days for the status to get updated.",

        "Beneficiary rejected by PFMS or Bank": "Dear <<Beneficiary Name>>, you have been rejected by PFMS or Bank because your aadhaar number is not enabled for DBT. To receive the benefit under PM Kisan scheme, you are requested to visit your bank and enable DBT for your bank account number which is seeded with your aadhaar number.",

        "PFMS Registration": "Dear <<Beneficiary Name>>, your payment would be credited to aadhar linked bank account. Please link your aadhaar with your active bank account and enable the account for DBT payment. If you have already done that, request you to wait for 7 days for the status to get updated.",


        ##### Bank account related query types
        "Bank account details correction": "Dear <<Beneficiary Name>>, payments are credited to aadhar linked bank account. Last installment of your PM Kisan benefit was credited to the bank account number <<Account Number>> of <<Bank Name>> bank on <<Last Installment Credit Date>>. If this bank details are wrong, please link your aadhaar with your active bank account and enable the account for DBT payment. If you have already done that, request you to wait for 7 days for the status to get updated. You can check your status using Know Your Status (KYS) module at https://pmkisan.gov.in/BeneficiaryStatus_New.aspx.",

        "Payment credited to wrong bank account": "Dear <<Beneficiary Name>>, last installment of your PM Kisan benefit was credited to the bank account number <<Account Number>> of <<Bank Name>> bank on <<Last Installment Credit Date>>. If the bank account does not belong to you, please check if your aadhaar is seeded with your active bank account. For further assistance, you can contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        "KYS does not show bank account details": "Dear <<Beneficiary Name>>, you can check your status using Know Your Status (KYS) module at https://pmkisan.gov.in/BeneficiaryStatus_New.aspx. Currently payment is credited to aadhar linked bank account. The 4 digit of the bank number will be visible in KYS after status is received from Bank.",


        ##### Registration
        "Registration rejected": "Dear <<Beneficiary Name>>, kindly re-register through the Self-Register module at https://pmkisan.gov.in/SearchSelfRegisterfarmerDetailsnew.aspx.",


        ##### Wrongly marked status in DB
        "Marked as ineligible": "Dear <<Beneficiary Name>>, you have been marked as ineligible because <<Ineligibility Reason>>. If you are not satisfied with the ineligibility reason, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the officer at <<Office Address>>. For further assistant, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

        # Dead
        "Marked as dead": "Dear <<Beneficiary Name>>, your payment has been suspended due to an unfortunate circumstance of a `Death` status being associated with your account. According to our records, beneficiary's date of death is <<Date of Death>>. If this status is incorrect and you want to revoke a death case, we kindly request you to update your KYC by visiting https://exlink.pmkisan.gov.in/aadharekyc.aspx to continue receiving the benefits of the PM Kisan scheme.",


        ##### Voluntary Surrender
        # Voluntary Surrender due to any reason
        "Surrender": "Dear <<Beneficiary Name>>, you can surrender your PM Kisan benefit by visiting https://pmkisan.gov.in/pmkisanbenefitsurrender.aspx.",
    },


    # Default response if none of the above intents
    "Default response": "Dear <<Beneficiary Name>>, you can check your status using Know Your Status (KYS) module at https://pmkisan.gov.in/BeneficiaryStatus_New.aspx. For information regarding the PM Kisan scheme and exclusion criteria, please visit https://pmkisan.gov.in/. If you are not satisfied, please contact the PM Kisan officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. If you are still not satisfied, please contact on the PM Kisan Samman Nidhi helpline number: 155261 / 011-24300606.",

    
    # Response for invalid queries like greeting messages, junk characters, etc.
    "Invalid query response": "Dear <<Beneficiary Name>>, please ask the question related to your PM Kisan account. You can click on the most frequently asked queries shown below."
}