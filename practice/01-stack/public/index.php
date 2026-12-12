<?php
declare(strict_types=1);
header('Content-Type: text/html; charset=UTF-8');
$id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT,
                   ['options' => ['min_range' => 1]]);
if ($id === false || $id === null) {
    http_response_code(400);
    exit('请输入正整数书号');
}
try {
    $dsn = getenv('BOOKS_DSN') ?: 'mysql:host=localhost;dbname=books_lab_08;charset=utf8mb4';
    $password = getenv('BOOKS_PASSWORD');
    if ($password === false || $password === '') {
        throw new RuntimeException('Missing local setting');
    }
    $db = new PDO($dsn, 'books_lab_reader', $password, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_EMULATE_PREPARES => false
    ]);
    $query = $db->prepare('SELECT title, stock FROM books WHERE id = ?');
    $query->execute([$id]);
    $book = $query->fetch(PDO::FETCH_ASSOC);
} catch (Throwable $e) {
    error_log('Book query failed: ' . get_class($e));
    http_response_code(503);
    exit('暂时无法查询');
}
if (!$book) {
    http_response_code(404);
    exit('没有这本书');
}
?>
<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><title>借阅查询</title>
<h1><?= htmlspecialchars($book['title'], ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></h1>
<p>可借 <?= (int) $book['stock'] ?> 本</p>
</html>
