# PM-Kisan
PM-Kisan - Pradhan Mantri Kisan Samman Nidhi

It's an AI Chatbot that resolves the farmer's grievance queries in quick time.
Goal is to:
- To provide automate various stages of the grievance redressal process, such as complaint registration,
categorization, and initial assessment.
- To handle a large volume of grievances efficiently and accurately.
- To provide prompt replies to beneficiaries and reduce the number of pending grievances to zero,
ensuring timely and effective grievance resolution.


### Problem Statement
The grievance resolution system of the Pradhan Mantri Kisan Samman Nidhi (PM KISAN) program faces
significant challenges in ensuring the timely and effective resolution of grievances raised by beneficiaries. These
challenges include:
- Manual issue resolution process: In the existing system, the grievances raised by the beneficiaries in
the portal are reviewed by the Block/District/State nodal offices and the solution is provided. The
current system heavily relies on manual processes for handling and resolving grievances, leading to
delays and potential errors in response generation.
- Overwhelming Volume of Grievances: The PM KISAN program receives a large number of grievances
from beneficiaries across the country. The existing system struggles to manage this high volume of
grievances, resulting in significant pending cases and prolonged resolution times.
- Inconsistent Response Times: Due to manual processes, beneficiaries experience inconsistent
response times to their grievances, leading to dissatisfaction and a lack of trust in the program.
- Inadequate Grievance Categorization and Analysis: Currently, the grievance categorization is limited
and there is lack of analysis of the grievances. The lack of analysis of grievances makes it challenging
to identify patterns, trends, and priority areas for timely interventions.


### Scope of work and key features
Develop an AI-powered grievance redressal system specifically tailored for PM KISAN beneficiaries. The
grievance redressal system should be able to
- The beneficiaries should be able to raise their grievances under the various categories defined and be
able to get accurate responses immediately. The system should be able to respond to queries raised by
beneficiaries related to the registration process, e-KYC process, beneficiary status, latest scheme
details, and payment details.
- Analyze historical grievance data and identify patterns for effective resolution strategies
- The system will be able to suggest a possible workaround to the beneficiaries in case his/her issue is
not resolved immediately. These types of grievances should also be sent to Block/District/State for
resolution.
- To enhance the user experience and provide better services to the farmers, the grievance redressal
system will be able to raise grievances in their native language.
- The system should be able to provide analysis on the following:
    - Number of grievances raised
    - Number of grievances resolved through AI
    - Number of repeated grievances raised
    - Number of grievances pending to be resolved
    - Analysis of the grievance responses shared by the AI
- The AI grievance redressal system will be initially integrated in the PM KISAN portal. However,
provisions should be made to integrate the same in the Mobile application/Chatbot in the future.
- The system should evolve based on feedback and outcome data ensuring that the system adapts to
evolving needs


### Expected outcome
- Beneficiaries receive prompt replies to their grievances, enhancing their experience and satisfaction.
- The number of pending grievances is reduced to zero, ensuring timely resolution for all beneficiaries.
- Authorities gain insights into patterns and trends in grievances, enabling more decision making.
- The grievance management system should continuously learn from new grievance data, user feedback, and
outcome data to improve their performance over time.


# How to setup
- `git clone git@github.com:WadhwaniAI/PM-Kisan.git`
- Create and activate the Virtual environment:
    - `pip install virtualenv`
    - `virtualenv -p /usr/bin/python venv_pm_kisan`
    - `source venv_pm_kisan/bin/activate`
- `pip install -r requirements.txt`
- `python app.py`
