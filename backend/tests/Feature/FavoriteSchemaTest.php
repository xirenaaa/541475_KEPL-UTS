<?php

namespace Tests\Feature;

use App\Models\Book;
use App\Models\User;
use Illuminate\Database\QueryException;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;
use Tests\TestCase;

class FavoriteSchemaTest extends TestCase
{
    use RefreshDatabase;

    public function test_migration_can_roll_back_and_run_again(): void
    {
        $migration = require database_path('migrations/2026_11_28_000001_create_favorites_table.php');
        $migration->down();
        $this->assertFalse(Schema::hasTable('favorites'));
        $migration->up();
        $this->assertTrue(Schema::hasTable('favorites'));
    }

    public function test_duplicate_user_book_is_rejected_by_database(): void
    {
        $row = $this->row();
        DB::table('favorites')->insert($row);
        $this->expectException(QueryException::class);
        DB::table('favorites')->insert([...$row, 'slot' => '2']);
    }

    public function test_duplicate_user_slot_is_rejected_by_database(): void
    {
        $row = $this->row();
        DB::table('favorites')->insert($row);
        $this->expectException(QueryException::class);
        DB::table('favorites')->insert([...$row, 'book_id' => Book::factory()->create()->id]);
    }

    public function test_fourth_slot_is_rejected_by_database(): void
    {
        $row = $this->row();
        foreach (['1', '2', '3'] as $slot) {
            DB::table('favorites')->insert([
                ...$row, 'book_id' => Book::factory()->create()->id, 'slot' => $slot,
            ]);
        }
        $this->expectException(QueryException::class);
        DB::table('favorites')->insert([...$row, 'slot' => '4']);
    }

    public function test_user_foreign_key_rejects_orphans(): void
    {
        $row = $this->row();
        $this->expectException(QueryException::class);
        DB::table('favorites')->insert([...$row, 'user_id' => 999999]);
    }

    public function test_book_foreign_key_rejects_orphans(): void
    {
        $row = $this->row();
        $this->expectException(QueryException::class);
        DB::table('favorites')->insert([...$row, 'book_id' => 999999]);
    }

    public function test_user_id_is_not_nullable(): void
    {
        $row = $this->row();
        $this->expectException(QueryException::class);
        DB::table('favorites')->insert([...$row, 'user_id' => null]);
    }

    public function test_book_id_is_not_nullable(): void
    {
        $row = $this->row();
        $this->expectException(QueryException::class);
        DB::table('favorites')->insert([...$row, 'book_id' => null]);
    }

    public function test_slot_is_not_nullable(): void
    {
        $row = $this->row();
        $this->expectException(QueryException::class);
        DB::table('favorites')->insert([...$row, 'slot' => null]);
    }

    public function test_deleting_book_cascades_to_favorites(): void
    {
        $row = $this->row();
        DB::table('favorites')->insert($row);
        Book::findOrFail($row['book_id'])->delete();
        $this->assertDatabaseCount('favorites', 0);
    }

    public function test_deleting_user_cascades_to_favorites(): void
    {
        $row = $this->row();
        DB::table('favorites')->insert($row);
        User::findOrFail($row['user_id'])->delete();
        $this->assertDatabaseCount('favorites', 0);
    }

    public function test_different_users_can_favorite_the_same_book_and_slot(): void
    {
        $row = $this->row();
        DB::table('favorites')->insert($row);
        DB::table('favorites')->insert([...$row, 'user_id' => User::factory()->create()->id]);
        $this->assertDatabaseCount('favorites', 2);
    }

    private function row(): array
    {
        return [
            'user_id' => User::factory()->create()->id,
            'book_id' => Book::factory()->create()->id,
            'slot' => '1',
        ];
    }
}
