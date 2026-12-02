# Registration & Portal Form Audit

## sources/hackathon_registrations_hackathon-signup.php.html
- `form`: {'method': 'POST', 'action': 'hackathon-register-process.php', 'id': 'signupForm'}
- `input`: {'type': 'hidden', 'name': 'csrf_token', 'value': '4e7a78b474ad93f4e1140e87145f86b6bc32015b773775140dca794e465f71fc'}
- `input`: {'type': 'radio', 'name': 'entry_category', 'value': 'NITC', 'required': None}
- `input`: {'type': 'radio', 'name': 'entry_category', 'value': 'Other', 'required': None}
- `input`: {'type': 'text', 'class': 'form-control', 'id': 'institute', 'name': 'institute', 'maxlength': '255', 'placeholder': 'Enter college / institution name', 'value': ''}
- `input`: {'type': 'text', 'class': 'form-control', 'id': 'team_name', 'name': 'team_name', 'maxlength': '30', 'required': None, 'placeholder': 'Enter your team name', 'value': ''}
- `input`: {'type': 'email', 'class': 'form-control', 'id': 'captain_email', 'name': 'captain_email', 'maxlength': '190', 'required': None, 'placeholder': 'Email address', 'value': ''}
- `input`: {'type': 'password', 'class': 'form-control', 'id': 'password', 'name': 'password', 'minlength': '8', 'required': None, 'autocomplete': 'new-password', 'placeholder': 'Create a password (minimum 8 characters)'}
- `input`: {'type': 'password', 'class': 'form-control', 'id': 'confirm_password', 'name': 'confirm_password', 'minlength': '8', 'required': None, 'autocomplete': 'new-password', 'placeholder': 'Re-enter your password'}
- `button`: {'type': 'submit', 'class': 'hk-register-btn'}
- `link`: {'text': 'Login here', 'href': 'hackathon-login.php'}
```js
const defaultInstitute = 'National Institute of Technology Calicut';

        const instituteField = document.getElementById('instituteField');
        const instituteInput = document.getElementById('institute');
        const captainEmailField = document.getElementById('captain_email');
        const emailNote = document.getElementById('emailNote');

        function toggleInstitute() {

            const selected = document.querySelector(
                'input[name="entry_category"]:checked'
            );

            const category = selected ? selected.value : '';

            if (category === 'NITC') {

                instituteInput.value = defaultInstitute;
                instituteInput.required = false;
                instituteInput.readOnly = true;

                instituteField.style.display = 'none';

                captainEmailField.setAttribute(
                    'pattern',
                    '^[A-Za-z0-9._%+-]+@nitc\\.ac\\.in$'
                );

                captainEmailField.setAttribute(
                    'title',
                    'For NITC teams, use your official @nitc.ac.in email address.'
                );

                emailNote.textContent =
                    'NITC teams must use an official @nitc.ac.in email address.';

                validateCaptainEmail();

            } else {

                // Other category: clear automatic NITC institute name.
                if (instituteInput.value.trim() === defaultInstitute) {
     
```

## sources/hackathon_registrations_hackathon-login.php.html
- `form`: {'method': 'POST', 'action': 'hackathon-login-process.php'}
- `input`: {'type': 'hidden', 'name': 'csrf_token', 'value': 'ebe551f5bd96c62248b9e20c7999ea007a5e650f1468f227a9db857ab454acb4'}
- `input`: {'type': 'email', 'class': 'form-control', 'id': 'captain_email', 'name': 'captain_email', 'maxlength': '190', 'required': None, 'autocomplete': 'email', 'placeholder': 'Enter registered email'}
- `input`: {'type': 'password', 'class': 'form-control', 'id': 'password', 'name': 'password', 'required': None, 'autocomplete': 'current-password', 'placeholder': 'Enter your password'}
- `button`: {'type': 'submit', 'class': 'hk-login-btn'}
- `link`: {'text': 'Register here', 'href': 'hackathon-signup.php'}

## sources/creg.php.html
- `link`: {'text': 'Colloquium 2027 Flyer', 'href': 'assets/file/flyer2027.pdf'}
- `link`: {'text': 'Colloquium 2027 Brochure', 'href': 'assets/file/brochure2027.pdf'}
- `link`: {'text': 'RCAI2027 Hackacthon Flyer', 'href': 'assets/file/hackflyer2027.pdf'}
- `link`: {'text': 'Colloquium 2027 Flyer', 'href': 'assets/file/flyer2027.pdf'}
- `link`: {'text': 'Call for Hackathon Participation', 'href': 'hackathon.php'}
- `link`: {'text': 'Hackathon', 'href': 'hackathon.php'}
- `link`: {'text': 'rcai2027@nitc.ac.in', 'href': 'mailto:rcai2027@nitc.ac.in'}
- `link`: {'text': 'Admin', 'href': 'admin/hackathon-admin-login.php'}

## sources/hackathon.php.html
- `link`: {'text': 'Colloquium 2027 Flyer', 'href': 'assets/file/flyer2027.pdf'}
- `link`: {'text': 'Colloquium 2027 Brochure', 'href': 'assets/file/brochure2027.pdf'}
- `link`: {'text': 'RCAI2027 Hackacthon Flyer', 'href': 'assets/file/hackflyer2027.pdf'}
- `link`: {'text': 'Colloquium 2027 Flyer', 'href': 'assets/file/flyer2027.pdf'}
- `link`: {'text': 'Call for Hackathon Participation', 'href': 'hackathon.php'}
- `link`: {'text': 'Hackathon', 'href': 'hackathon.php'}
- `link`: {'text': 'Register Your Team →', 'href': 'hackathon/registrations/hackathon-signup.php'}
- `link`: {'text': 'Register Your Team Now →', 'href': 'hackathon/registrations/hackathon-signup.php'}
- `link`: {'text': 'Admin', 'href': 'admin/hackathon-admin-login.php'}

## sources/venue.php.html
- `link`: {'text': 'Colloquium 2027 Flyer', 'href': 'assets/file/flyer2027.pdf'}
- `link`: {'text': 'Colloquium 2027 Brochure', 'href': 'assets/file/brochure2027.pdf'}
- `link`: {'text': 'RCAI2027 Hackacthon Flyer', 'href': 'assets/file/hackflyer2027.pdf'}
- `link`: {'text': 'Colloquium 2027 Flyer', 'href': 'assets/file/flyer2027.pdf'}
- `link`: {'text': 'Call for Hackathon Participation', 'href': 'hackathon.php'}
- `link`: {'text': 'Hackathon', 'href': 'hackathon.php'}
- `link`: {'text': 'View on Google Maps', 'href': 'https://maps.app.goo.gl/cUtbP9fAWkPEQrnSA'}
- `iframe`: {'src': 'https://www.google.com/maps?q=National+Institute+of+Technology+Calicut,+Kozhikode,+Kerala&output=embed', 'style': 'border:0;', 'allowfullscreen': '', 'aria-hidden': 'false', 'tabindex': '0'}
- `link`: {'text': 'Admin', 'href': 'admin/hackathon-admin-login.php'}

## sources/registration.php.html
- `link`: {'text': 'Colloquium 2027 Flyer', 'href': 'assets/file/flyer2027.pdf'}
- `link`: {'text': 'Colloquium 2027 Brochure', 'href': 'assets/file/brochure2027.pdf'}
- `link`: {'text': 'RCAI2027 Hackacthon Flyer', 'href': 'assets/file/hackflyer2027.pdf'}
- `link`: {'text': 'Colloquium 2027 Flyer', 'href': 'assets/file/flyer2027.pdf'}
- `link`: {'text': 'Call for Hackathon Participation', 'href': 'hackathon.php'}
- `link`: {'text': 'Hackathon', 'href': 'hackathon.php'}
- `form`: {'action': 'create_order.php', 'method': 'POST', 'enctype': 'multipart/form-data'}
- `input`: {'type': 'text', 'class': 'form-control', 'name': 'name', 'maxlength': '150', 'placeholder': 'Enter your full name', 'autocomplete': 'name', 'required': None}
- `select`: {'class': 'form-control', 'name': 'gender', 'required': None}
- `option`: {'value': ''}
- `option`: {'value': 'Male'}
- `option`: {'value': 'Female'}
- `option`: {'value': 'Other'}
- `option`: {'value': 'Prefer not to say'}
- `input`: {'type': 'email', 'class': 'form-control', 'name': 'email', 'maxlength': '190', 'placeholder': 'Enter your email', 'autocomplete': 'email', 'required': None}
- `input`: {'type': 'tel', 'class': 'form-control', 'name': 'phone', 'maxlength': '30', 'placeholder': 'Enter phone number', 'autocomplete': 'tel', 'required': None}
- `select`: {'class': 'form-control', 'name': 'nationality', 'id': 'nationality', 'required': None}
- `option`: {'value': ''}
- `option`: {'value': 'indian'}
- `option`: {'value': 'Other'}
- `input`: {'type': 'text', 'class': 'form-control', 'name': 'affiliation', 'maxlength': '200', 'placeholder': 'University / Organisation', 'required': None}
- `select`: {'class': 'form-control', 'name': 'category', 'id': 'category', 'required': None}
- `option`: {'value': ''}
- `option`: {'value': 'author'}
- `option`: {'value': 'student'}
- `option`: {'value': 'academic'}
- `option`: {'value': 'industry'}
- `option`: {'value': 'attendee'}
- `input`: {'type': 'text', 'class': 'form-control', 'name': 'paper_id', 'id': 'paper_id', 'maxlength': '50', 'placeholder': 'Enter accepted paper ID'}
- `input`: {'type': 'text', 'class': 'form-control', 'name': 'paper_title', 'id': 'paper_title', 'maxlength': '500', 'placeholder': 'Enter paper title'}
- `input`: {'type': 'text', 'class': 'form-control', 'id': 'registration_fee_display', 'value': 'Select nationality and category', 'readonly': None}
- `input`: {'type': 'hidden', 'name': 'registration_fee', 'id': 'registration_fee'}
- `input`: {'type': 'date', 'class': 'form-control', 'name': 'transaction_date', 'required': None}
- `input`: {'type': 'text', 'class': 'form-control', 'name': 'transaction_id', 'maxlength': '150', 'placeholder': 'Enter transaction ID / reference number', 'required': None}
- `input`: {'type': 'file', 'class': 'form-control', 'name': 'payment_receipt', 'accept': '.pdf,.png,.jpg,.jpeg'}
- `input`: {'type': 'file', 'class': 'form-control', 'name': 'id_document', 'accept': '.pdf,.png,.jpg,.jpeg'}
- `textarea`: {'class': 'form-control', 'name': 'remarks', 'rows': '4', 'maxlength': '1000', 'placeholder': 'Enter any additional information or remarks', 'style': 'height:auto;'}
- `input`: {'type': 'checkbox', 'name': 'agree', 'value': '1', 'required': None}
- `button`: {'type': 'submit', 'class': 'registration-submit'}
- `link`: {'text': 'Admin', 'href': 'admin/hackathon-admin-login.php'}
```js
document.querySelector('form').addEventListener('submit', function(e) {

            const allowedTypes = [
                'application/pdf',
                'image/png',
                'image/jpeg'
            ];

            const maxSize = 10 * 1024 * 1024;

            const files = [
                document.querySelector('[name="payment_receipt"]'),
                document.querySelector('[name="id_document"]')
            ];

            for (const input of files) {

                if (input.files.length > 0) {

                    const file = input.files[0];

                    if (!allowedTypes.includes(file.type)) {
                        alert('Only PDF, PNG and JPG files are allowed.');
                        e.preventDefault();
                        return;
                    }

                    if (file.size > maxSize) {
                        alert('File size should not exceed 10MB.');
                        e.preventDefault();
                        return;
                    }
                }
            }
        });
```
```js
const category = document.getElementById('category');
        const paperId = document.getElementById('paper_id');
        const paperTitle = document.getElementById('paper_title');

        function updateAuthorFields() {

            const isAuthor = category.value === 'author';

            document.querySelectorAll('.author-fields').forEach(field => {
                field.style.display = isAuthor ? 'block' : 'none';
            });

            paperId.required = isAuthor;
            paperTitle.required = isAuthor;

            if (!isAuthor) {
                paperId.value = '';
                paperTitle.value = '';
            }
        }

        category.addEventListener('change', updateAuthorFields);

        updateAuthorFields();
```
