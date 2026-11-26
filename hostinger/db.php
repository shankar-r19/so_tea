<?php
// Shared helpers: loads config.php and opens the MySQL connection.

function sotea_config(): array
{
    static $config = null;
    if ($config === null) {
        $path = __DIR__ . '/config.php';
        if (!is_file($path)) {
            throw new RuntimeException('config.php is missing. Copy config.example.php to config.php and fill it in.');
        }
        $config = require $path;
    }
    return $config;
}

function sotea_db(): mysqli
{
    $c = sotea_config();
    mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
    $conn = new mysqli($c['db_host'], $c['db_user'], $c['db_pass'], $c['db_name']);
    $conn->set_charset('utf8mb4');
    return $conn;
}
