<?php
// Receives preorders from the form on index.html (POST /api/preorder, JSON body),
// saves them to MySQL and emails a notification.

require __DIR__ . '/../db.php';

header('Content-Type: application/json; charset=utf-8');

function respond(int $status, string $state, string $message): void
{
    http_response_code($status);
    echo json_encode(['status' => $state, 'message' => $message]);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    respond(405, 'error', 'Use POST to submit a preorder.');
}

// Accept JSON (what index.html sends) or a regular form post.
$input = $_POST;
$contentType = $_SERVER['CONTENT_TYPE'] ?? '';
if (stripos($contentType, 'application/json') !== false) {
    $decoded = json_decode(file_get_contents('php://input'), true);
    $input = is_array($decoded) ? $decoded : [];
}

function field(array $input, string $key, int $max = 255): string
{
    $value = $input[$key] ?? '';
    if (!is_scalar($value)) {
        return '';
    }
    // Strip control characters (incl. newlines) and cap the length.
    $value = trim(preg_replace('/[\x00-\x1F\x7F]+/u', ' ', (string) $value));
    return mb_substr($value, 0, $max);
}

$name           = field($input, 'name');
$email          = field($input, 'email');
$colour         = field($input, 'colour');
$product        = field($input, 'product');
$size           = field($input, 'size', 50);
$source         = field($input, 'source');
$preorder_price = field($input, 'preorder_price', 50);

if ($email === '' || $product === '') {
    respond(400, 'error', 'Email and product are required.');
}
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    respond(400, 'error', 'Please enter a valid email address.');
}

try {
    $config = sotea_config();
    $conn = sotea_db();
    $stmt = $conn->prepare(
        'INSERT INTO preorder_records (name, email, colour, product, size, source, preorder_price)
         VALUES (?, ?, ?, ?, ?, ?, ?)'
    );
    $stmt->bind_param('sssssss', $name, $email, $colour, $product, $size, $source, $preorder_price);
    $stmt->execute();
    $stmt->close();
    $conn->close();
} catch (Throwable $e) {
    error_log('so tea preorder save failed: ' . $e->getMessage());
    respond(500, 'error', 'Could not save your preorder. Please try again.');
}

// Email notification. A mail failure shouldn't fail the order — it's already saved.
$message = "New so tea preorder\n\n"
    . "Name: $name\n"
    . "Email: $email\n"
    . "Colour: $colour\n"
    . "Product: $product\n"
    . "Size: $size\n"
    . "Source: $source\n"
    . "Preorder price: $preorder_price\n";

$headers = 'From: ' . $config['notify_from'] . "\r\n"
    . "Reply-To: $email\r\n"
    . "Content-Type: text/plain; charset=UTF-8\r\n";

if (!@mail($config['notify_to'], 'New so tea preorder', $message, $headers)) {
    error_log('so tea preorder email failed for ' . $email);
}

respond(201, 'success', 'Preorder saved.');
