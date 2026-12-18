<?php

// Run inside the backend container; all demonstration rows are rolled back.
require '/app/vendor/autoload.php';
$app = require '/app/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();

use App\Models\Book;
use App\Models\User;
use Illuminate\Database\QueryException;
use Illuminate\Support\Facades\DB;

if (DB::getDriverName() !== 'mysql') {
    throw new RuntimeException('This verification must run against the Compose MariaDB service.');
}

DB::beginTransaction();
try {
    echo 'Database: '.DB::selectOne('SELECT VERSION() AS version')->version.PHP_EOL;
    echo 'SQL mode: '.DB::selectOne('SELECT @@SESSION.sql_mode AS mode')->mode.PHP_EOL;
    $user = User::create(['name' => 'Schema verification',
        'email' => 'schema-'.bin2hex(random_bytes(5)).'@example.test', 'password' => 'unused-demo-password']);
    $book = Book::create(['title' => 'Schema fixture', 'author' => 'P11b', 'isbn' => bin2hex(random_bytes(8))]);
    $book2 = Book::create(['title' => 'Schema fixture 2', 'author' => 'P11b', 'isbn' => bin2hex(random_bytes(8))]);
    $row = ['user_id' => $user->id, 'book_id' => $book->id, 'slot' => '1'];
    DB::table('favorites')->insert($row);
    $invalid = [
        'UNIQUE(user_id, book_id)' => [...$row, 'slot' => '2'],
        'UNIQUE(user_id, slot)' => [...$row, 'book_id' => $book2->id],
        'ENUM rejects slot 4' => [...$row, 'book_id' => $book2->id, 'slot' => '4'],
        'user_id NOT NULL' => [...$row, 'user_id' => null],
        'book_id NOT NULL' => [...$row, 'book_id' => null, 'slot' => '2'],
        'slot NOT NULL' => [...$row, 'book_id' => $book2->id, 'slot' => null],
        'FK users rejects orphan' => [...$row, 'user_id' => 999999999],
        'FK books rejects orphan' => [...$row, 'book_id' => 999999999, 'slot' => '2'],
    ];
    foreach ($invalid as $label => $values) {
        try {
            DB::table('favorites')->insert($values);
            throw new RuntimeException('FAILED: '.$label);
        } catch (QueryException $exception) {
            echo 'PASS '.$label.' (SQLSTATE '.$exception->errorInfo[0].')'.PHP_EOL;
        }
    }
    $book->delete();
    if (DB::table('favorites')->where('user_id', $user->id)->exists()) {
        throw new RuntimeException('FAILED book cascade');
    }
    echo 'PASS book ON DELETE CASCADE'.PHP_EOL;
    DB::table('favorites')->insert([...$row, 'book_id' => $book2->id]);
    $user->delete();
    if (DB::table('favorites')->where('user_id', $user->id)->exists()) {
        throw new RuntimeException('FAILED user cascade');
    }
    echo 'PASS user ON DELETE CASCADE'.PHP_EOL;
    echo 'Schema: '.DB::selectOne('SHOW CREATE TABLE favorites')->{'Create Table'}.PHP_EOL;
} finally {
    DB::rollBack();
    echo 'Verification transaction rolled back.'.PHP_EOL;
}
