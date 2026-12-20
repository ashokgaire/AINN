/**
 * CMP 342 — student submission form (Google Apps Script).
 *
 * Paste this whole file into a new project at https://script.google.com while signed in
 * with your NCIT Google account, then run setup() once. It creates:
 *   - a Google Form "CMP 342 · Submit your work" (NCIT accounts only, verified email),
 *   - a Google Sheet that logs every submission,
 *   - a trigger that emails each submission to you with the uploaded files attached,
 *     plus a receipt to the student.
 * Google does not let scripts create a file-upload question: add that one by hand
 * (see the instructions this script prints in the log).
 *
 * No email address is stored here: mail goes to the account that runs the script,
 * unless you fill in LECTURER_EMAIL.
 */

const LECTURER_EMAIL = '';          // leave empty = the Google account running this script
const SEND_STUDENT_RECEIPT = true;  // email the student a confirmation
const MAX_ATTACH_BYTES = 20 * 1024 * 1024; // bigger uploads are sent as Drive links instead

const TITLES = {
  form: 'CMP 342 · Submit your work',
  name: 'Full name',
  roll: 'Roll number',
  type: 'Submission type',
  item: 'What are you submitting?',
  notes: 'Notes for the lecturer (optional)',
};
const TYPES = ['Lab', 'Take-home task', 'Course project milestone', 'Final assignment', 'Other'];

/** Run once. */
function setup() {
  const props = PropertiesService.getScriptProperties();
  if (props.getProperty('FORM_ID')) {
    throw new Error('Already set up (form ' + props.getProperty('FORM_ID') +
      '). Run printLinks() to see the links, or reset() to start over.');
  }

  const form = FormApp.create(TITLES.form)
    .setDescription('Artificial Intelligence (CMP 342), NCIT. Sign in with your ncit.edu.np account. ' +
      'Upload your notebook (.ipynb), code, PDF report or a .zip. You will receive an email receipt.')
    .setConfirmationMessage('Submitted. A receipt has been sent to your NCIT email.')
    .setAllowResponseEdits(false)
    .setLimitOneResponsePerUser(false)
    .setShowLinkToRespondAgain(true);

  // NCIT accounts only + record each student's verified email.
  try { form.setRequireLogin(true); } catch (err) { Logger.log('Could not restrict to NCIT accounts: ' + err); }
  try { form.setEmailCollectionType(FormApp.EmailCollectionType.VERIFIED); }
  catch (err) { form.setCollectEmail(true); }

  form.addTextItem().setTitle(TITLES.name).setRequired(true);
  form.addTextItem().setTitle(TITLES.roll).setRequired(true);
  form.addListItem().setTitle(TITLES.type).setChoiceValues(TYPES).setRequired(true);
  form.addTextItem().setTitle(TITLES.item)
    .setHelpText('Filled in automatically when you use the Submit button on the course website, e.g. "Ch 3 · Lab 2".')
    .setRequired(true);
  form.addParagraphTextItem().setTitle(TITLES.notes);

  const sheet = SpreadsheetApp.create('CMP 342 · Submissions (responses)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  ScriptApp.newTrigger('onSubmit').forForm(form).onFormSubmit().create();

  props.setProperty('FORM_ID', form.getId());
  props.setProperty('SHEET_ID', sheet.getId());
  printLinks();
}

/** Prints the links to share and the prefill template for the website. */
function printLinks() {
  const props = PropertiesService.getScriptProperties();
  const form = FormApp.openById(props.getProperty('FORM_ID'));
  const items = form.getItems();
  const find = (title) => items.filter((it) => it.getTitle() === title)[0];

  const prefill = form.createResponse()
    .withItemResponse(find(TITLES.type).asListItem().createResponse('Lab'))
    .withItemResponse(find(TITLES.item).asTextItem().createResponse('ITEM_PLACEHOLDER'))
    .toPrefilledUrl();

  Logger.log('\n==== Copy everything between the lines and send it to Claude ====\n' +
    'Form (students):   ' + form.getPublishedUrl() + '\n' +
    'Prefill template:  ' + prefill + '\n' +
    '==================================================================\n\n' +
    'Edit form:         ' + form.getEditUrl() + '\n' +
    'Responses sheet:   https://docs.google.com/spreadsheets/d/' + props.getProperty('SHEET_ID') + '\n' +
    'Emails go to:      ' + lecturerEmail_() + '\n\n' +
    'NEXT (by hand): open "Edit form", add a question of type "File upload" titled "Your files",\n' +
    'make it required, allow up to 5 files, max size 100 MB, and click Continue on the Drive notice.');
}

/** Trigger: runs on every submission. */
function onSubmit(e) {
  const response = e.response;
  const answers = {};
  const fileIds = [];
  response.getItemResponses().forEach((ir) => {
    const item = ir.getItem();
    if (item.getType() === FormApp.ItemType.FILE_UPLOAD) {
      [].concat(ir.getResponse() || []).forEach((id) => fileIds.push(id));
    } else {
      answers[item.getTitle()] = String(ir.getResponse() || '').trim();
    }
  });

  const studentEmail = response.getRespondentEmail();
  const name = answers[TITLES.name] || '(no name)';
  const roll = answers[TITLES.roll] || '(no roll)';
  const what = answers[TITLES.item] || answers[TITLES.type] || 'Submission';
  const when = Utilities.formatDate(response.getTimestamp(), 'Asia/Kathmandu', 'yyyy-MM-dd HH:mm');

  // Rename uploads so they sort by student, and attach them if small enough.
  const attachments = [];
  const links = [];
  let total = 0;
  fileIds.forEach((id) => {
    const file = DriveApp.getFileById(id);
    const clean = (roll + ' - ' + name + ' - ' + what).replace(/[\\/:*?"<>|]+/g, '_');
    file.setName(clean + ' - ' + file.getName());
    links.push('<li><a href="' + file.getUrl() + '">' + escape_(file.getName()) + '</a> (' +
      Math.ceil(file.getSize() / 1024) + ' KB)</li>');
    if (total + file.getSize() <= MAX_ATTACH_BYTES) {
      attachments.push(file.getBlob());
      total += file.getSize();
    }
  });

  const rows = Object.keys(answers).map((k) =>
    '<tr><td style="padding:4px 12px 4px 0;color:#5e6f80">' + escape_(k) + '</td><td>' +
    escape_(answers[k]).replace(/\n/g, '<br>') + '</td></tr>').join('');
  const skipped = fileIds.length - attachments.length;

  MailApp.sendEmail({
    to: lecturerEmail_(),
    replyTo: studentEmail || undefined,
    subject: '[CMP342] ' + what + ' — ' + name + ' (' + roll + ')',
    htmlBody: '<p><b>' + escape_(name) + '</b> (' + escape_(roll) + ', ' + escape_(studentEmail || 'no email') +
      ') submitted <b>' + escape_(what) + '</b> at ' + when + ' (Nepal time).</p>' +
      '<table>' + rows + '</table>' +
      '<p>Files (' + fileIds.length + '):</p><ul>' + (links.join('') || '<li>none</li>') + '</ul>' +
      (skipped ? '<p>' + skipped + ' file(s) were too large to attach; use the Drive links.</p>' : ''),
    attachments: attachments,
    name: 'CMP 342 Submissions',
  });

  if (SEND_STUDENT_RECEIPT && studentEmail) {
    MailApp.sendEmail({
      to: studentEmail,
      subject: 'Received: CMP 342 ' + what,
      htmlBody: '<p>Hi ' + escape_(name) + ',</p><p>Your submission <b>' + escape_(what) +
        '</b> was received at ' + when + ' (Nepal time) with ' + fileIds.length + ' file(s).</p>' +
        '<p>Keep this email as your receipt.</p><p>CMP 342 · Artificial Intelligence</p>',
      name: 'CMP 342 Submissions',
    });
  }
}

/** Deletes the trigger and forgets the form (the form and sheet stay in your Drive). */
function reset() {
  ScriptApp.getProjectTriggers().forEach((t) => ScriptApp.deleteTrigger(t));
  PropertiesService.getScriptProperties().deleteAllProperties();
  Logger.log('Reset done. Run setup() to create a new form.');
}

function lecturerEmail_() {
  return LECTURER_EMAIL || Session.getEffectiveUser().getEmail();
}

function escape_(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
