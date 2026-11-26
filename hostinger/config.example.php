<?php
// Copy this file to config.php (same folder) on the server and fill in real values.
// config.php is git-ignored and blocked from web access by .htaccess.

return [
    // hPanel → Databases → MySQL Databases
    'db_host' => 'localhost',
    'db_name' => 'u000000000_sotea',
    'db_user' => 'u000000000_sotea',
    'db_pass' => 'change-me',

    // Where new-order notifications go, and the sender address
    // (use a mailbox on your own domain so it isn't marked as spam).
    'notify_to'   => 'shankar@sotea.co.uk',
    'notify_from' => 'no-reply@sotea.co.uk',

];
