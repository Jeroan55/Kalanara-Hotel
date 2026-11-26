<?php
/**
 * Create (or update) the Contact Form 7 form. Prints the form's ID.
 * Run by setup.sh:  wp eval-file /scripts/contact-form.php
 * File: wordpress/scripts/contact-form.php
 */
if ( ! class_exists( 'WPCF7_ContactForm' ) ) {
	WP_CLI::error( 'Contact Form 7 is not active.' );
}

// CF7 "form tags": [type* name options]. The * makes a field required;
// CF7 validates every field again on the server when the form is sent.
$markup = <<<'FORM'
<div class="form__row form__row--2">
<label>Full name *
[text* your-name autocomplete:name maxlength:80]</label>
<label>Email *
[email* your-email autocomplete:email]</label>
</div>
<div class="form__row form__row--2">
<label>Phone (optional)
[tel your-phone autocomplete:tel maxlength:20]</label>
<label>Subject *
[select* your-subject include_blank "An existing booking" "Planning a stay" "Meetings & events" "Restaurant & spa" "Something else"]</label>
</div>
<label>Message *
[textarea* your-message minlength:10 maxlength:2000]</label>
[acceptance your-consent] I agree that Kalanara may use my details to reply to this message, as described in the privacy policy. [/acceptance]
[submit "Send message"]
FORM;

$existing = (int) get_option( 'kalanara_contact_form_id' );
$form     = $existing ? wpcf7_contact_form( $existing ) : null;
if ( ! $form ) {
	$form = WPCF7_ContactForm::get_template( array( 'title' => 'Contact' ) );
}

$form->set_properties( array(
	'form'                => $markup,
	'mail'                => array(
		'active'             => true,
		'subject'            => 'Website message: [your-subject]',
		'sender'             => 'Kalanara website <wordpress@example.com>',
		'recipient'          => get_option( 'admin_email' ),
		'body'               => "From: [your-name] <[your-email]>\nPhone: [your-phone]\nSubject: [your-subject]\n\n[your-message]",
		'additional_headers' => 'Reply-To: [your-email]',
		'attachments'        => '',
		'use_html'           => false,
		'exclude_blank'      => true,
	),
	// Local development has no mail server: skip sending, but still validate the
	// form and store each message in Flamingo (wp-admin → Flamingo → Inbound Messages).
	'additional_settings' => "skip_mail: on",
	'messages'            => array_merge( $form->prop( 'messages' ), array(
		'mail_sent_ok' => 'Thank you, your message has been received. Our team usually replies within one working day. (Demo: no email is sent.)',
	) ),
) );

$id = $form->save();
update_option( 'kalanara_contact_form_id', $id );
echo $id;
