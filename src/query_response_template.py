QUERY_RESPONSE_TEMPLATE = {
    # Ineligible
    "RJCT": {
        "Ineligible": "Dear <<Beneficiary Name>>, you have been marked as ineligible on <<Ineligibility Date>> because <<Ineligibility Reason>>. If you are not satisfied with the ineligibility reason, please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>>, or you can also visit the Officer at <<Office Address>>.",

        ##### Surrender
        # Voluntary Surrender due to any reason
        "Surrender": "Dear <<Beneficiary Name>>, you can surrender your PM KISAN benefit by visiting https://pmkisan.gov.in/pmkisanbenefitsurrender.aspx",

        # beneficiary became dead now
        "Dead": "Dear <<Beneficiary Name>>, you are requested to kindly visit the Officer at <<Office Address>>. with death certificate of the deceased beneficiary and please close the account of the beneficiary.",
    },

    # Eligible
    "ACCP": {
        ##### Does not fultil mandatory requirements # TODO: Need to add templates based on the MISSING information from DB
        "Does not fulfil mandatory requirements": "Dear <<Beneficiary Name>>, your <<Missing Mandatory Requirements>>. Please complete it at the earliest to start receiving your due instalments.",


        ##### Marked as
        # Dead
        "Marked as dead": "Dear <<Beneficiary Name>>, your payment has been suspended due to an unfortunate circumstance of a ""Death"" status being associated with your account. According to our records, beneficiary's date of death is <<Date of Death>>. If this status is incorrect, we kindly request you to undergo e-KYC through biometric or face authentication to continue receiving the benefits in the scheme.",

        # Tax payer
        "Marked as tax payer": "Dear <<Beneficiary Name>> your payment has been stopped as you have been identified as a taxpayer. According to the guidelines of the PM KISAN scheme, individuals who are income tax payees are ineligible to avail the benefits of the scheme.",

        # Inactive
        "Marked inactive": "Dear <<Beneficiary Name>>, your are marked inactive due to <<Inactive Reason>>. If you are not satisfied with the reason, please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",


        ##### Payment
        # Payment pending
        "Payment pending at <<district/state/block>> level": "Dear <<Beneficiary Name>>, your payment is pending at the <<district/state/block>> level. Your payment will be paid once your application is approved by the <<district/state/block>> officer. If you are not satisfied with the stop payment reason, please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",

        "Payment pending due to inactive status": "Kindly check KYS(Know you status) module in Farmer’s Corner. Please ensure that your Aadhaar number is linked with your Bank Account at your bank branch.",

        # Payment issue
        "Payment credited to wrong aadhar number": "Dear <<Beneficiary Name>>, you can check your status using Know your Status (KYS) module. Currently Payment is credited to Aadhar seeded bank account. If amount is not credited in your account , please visit your bank and correct the Aadhar seeding",

        "Payment failure": "Dear <<Beneficiary Name>>, your transaction has failed due to <<reason>>. Please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>. for further information",

        # Payment status
        "Payment status not known": "Dear <<Beneficiary Name>>, you can check your status using Know your Status (KYS) module.",

        "Didn't receive payment but status shows payment processed": "Dear <<Beneficiary Name>>, you can check your status using Know your Status (KYS) module. If you are not satisfied with the status, please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",

        "Next instalment payment information": "Dear <<Beneficiary Name>>, to know the next instalment payment information request you to kindly keep visiting the PM KISAN portal.",

        # Payment stopped
        "Payment Stopped": "Dear <<Beneficiary Name>>, your payment has been stopped due to <<Stop Payment Reason>>. If you are not satisfied with the stop payment reason, please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",

        "Marked as stop payment": "Dear <<Beneficiary Name>>, your bank account linked with Aadhaar is closed. You are required to seed your Aadhaar with an active bank account and make sure your account is enabled for DBT to get regular benefit of PM KISAN scheme.",


        ##### Profile correction related templates
        # Mobile number correction
        "Mobile number correction": "Dear <<Beneficiary Name>>, you can update your mobile number by visiting the <<Updation Module Link>> available on the PM KISAN portal.",

        # Incorrect aadhar details
        "Incorrect aadhar details": "Dear <<Beneficiary Name>> To receive the benefits under PM KISAN, you can correct your Aadhar number using the <<Aadhar number Correction Module Link>>. In case of any issue in the above link, you can visit the nearest bank branch and ensure that your Aadhaar number is linked with your Bank Account. But if you are from Assam, Meghalaya, or Jammu & Kashmir, you are requested to correct your Aadhaar number by using “Edit Aadhaar” functionality on the PM KISAN portal and complete your e-KYC.",

        # Aadhar not linked with bank account
        "Aadhar not linked with bank account": "Dear <<Beneficiary Name>>, please ensure that your Aadhaar is seeded with your active bank account and is enabled for receiving DBT.",

        "Bank account not enabled for DBT": "Dear <<Beneficiary Name>>, please ensure that your Aadhaar is seeded with your active bank account and is enabled for receiving DBT.",

        # Gender correction
        "Gender correction": "Dear <<Beneficiary Name>>, in case of an error in your gender information, you can rectify it by visiting https://pmkisan.gov.in/EditAadharName_Pub.aspx available on the PM KISAN portal.",

        # Name correction
        "Name correction": "Dear <<Beneficiary Name>>, you have the option to rectify your name in PM KISAN to match your Aadhaar details. To proceed with the correction, we kindly request you to visit the <<link of update module>> provided for this purpose.",

        # e-KYC correction
        "e-KYC correction": "Kindly check KYS (Know you status) module in Farmer’s Corner. Please ensure that your Aadhaar number is linked with your Bank Account at your bank branch",

        # DOB correction
        "DOB correction": "Dear <<Beneficiary Name>>, you can correct/update your DOB in PM KISAN using the <<DOB Correction Module Link>>",

        # Address correction
        "Address correction": "Dear <<Beneficiary Name>> by visiting the nearest office, you can provide the updated and accurate location details, ensuring that your information aligns with your current address.",

        # Social category correction
        "Social category correction": "Dear <<Beneficiary Name>>, please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",

        # Beneficiary does not belong to panchayat
        "Does not belong to panchayat": "Kindly provide account No. / registration number, state, district, subDistrict. and check with List/RFT/FTO link.",


        ##### Verification pending
        # Farmer profile verification pending
        "Farmer profile verification pending": "Dear <<Beneficiary Name>>, you can check your status using Know your Status (KYS) module. As per the status from our records, your verification is pending at <<State/District/Block>> level. please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",

        # Land verification pending
        "Land verification pending": "Dear <<Beneficiary Name>>, to be eligible under PM KISAN, we kindly request you to visit the Officer at <<Office Address>>. along with your land documents and update your land ownership details in PM KISAN.",


        #### Account revalidation
        "Account revalidation": "Dear <<Beneficiary Name>>, please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",


        ##### PFMS
        "Record rejected by PFMS": "Dear <<Beneficiary Name>>, your record has been rejected by PFMS due to <<Reason>>. Please link your Aadhaar no. with your active bank account and enable the account for DBT payment. If you have already done that, request you to wait for 7 days for the status to get updated.",

        "Rejected by PFMS or Bank": "Dear <<Beneficiary name>>, you have not received your payment as your Aadhaar number is not enabled for DBT. To receive the benefit under PM KISAN scheme, you are requested to visit your bank and enable DBT for your bank account number which is seeded with your Aadhaar number.",

        "PFMS Registration": "Dear <<Beneficiary Name>>, Your payment would be credited to Aadhar linked bank account. Please link your Aadhaar no. with your active bank account and enable the account for DBT payment. If you have already done that, request you to wait for 7 days for the status to get updated.",


        ##### Bank related query types
        "Bank details correction": "Dear <<Beneficiary Name>>, Your payment would be credited to Aadhar linked bank account. Please link your Aadhaar no. with your active bank account and enable the account for DBT payment. If you have already done that, request you to wait for 7 days for the status to get updated.",

        "Payment credited to wrong bank account": "Your PM KISAN benefit was credited in the bank account number <<Account Number>> of <<Bank Name>> bank on <<Last Instalment Credit Date>>. If the bank account does not belong to you, please check if your Aadhaar is seeded with your active bank account or contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",

        "KYS does not show bank account details": "Dear <<Beneficiary Name>>, you can check your status using Know Your Status (KYS) by visiting https://pmkisan.gov.in/BeneficiaryStatus_New.aspx. Currently payment is credited to Aadhar linked bank account. The 4 digit of the bank number will be visible in KYS after status is received from Bank.",


        ##### Registration
        "Registration rejection": "Dear <<Beneficiary name>>, kindly re-register through the Self-Register window",


        ##### Wrongly marked status in DB
        "Wrongly marked as ineligible": "Dear <<Beneficiary Name>>, you have been marked as Ineligible due to <<Ineligibility Reason>>. If you are not satisfied with the ineligibility reason, please contact the PM KISAN Officer <<Name of Officer>> on <<Phone Number>> or you can also visit the Officer at <<Office Address>>.",

        "Mistakenly marked as dead": "Dear <<Beneficiary Name>>, you have been marked as dead. To revoke a death case, you are requested to complete your e-KYC through biometric or face authentication to continue receiving the benefits in the scheme.",

    }
}