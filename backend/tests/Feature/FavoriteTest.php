<?php

namespace Tests\Feature;

use App\Models\Book;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class FavoriteTest extends TestCase
{
    use RefreshDatabase;

    private function login(): User
    {
        $user = User::factory()->create();
        Sanctum::actingAs($user);

        return $user;
    }

    private function fillFavorites(User $user): array
    {
        $books = Book::factory()->count(3)->create();
        foreach ($books as $index => $book) {
            DB::table('favorites')->insert([
                'user_id' => $user->id, 'book_id' => $book->id,
                'slot' => (string) ($index + 1),
            ]);
        }

        return $books->all();
    }

    // AC2: this exact test must fail before endpoint implementation.
    public function test_fourth_different_favorite_is_rejected_with_422(): void
    {
        $user = $this->login();
        $this->fillFavorites($user);
        $fourth = Book::factory()->create();

        $this->postJson('/api/favorites', ['book_id' => $fourth->id])
            ->assertStatus(422)
            ->assertJsonPath('message', 'Maksimal 3 buku favorit per pengguna.')
            ->assertJsonValidationErrors('book_id');

        $this->assertDatabaseCount('favorites', 3);
        $this->assertDatabaseMissing('favorites', ['user_id' => $user->id, 'book_id' => $fourth->id]);
    }

    // AC1: saved data survives another HTTP request; book fields match contract.
    public function test_user_can_add_three_books_and_read_saved_favorites(): void
    {
        $user = $this->login();
        $books = Book::factory()->count(3)->create();
        foreach ($books as $book) {
            $this->postJson('/api/favorites', ['book_id' => $book->id])
                ->assertCreated()
                ->assertJsonPath('message', 'Buku ditambahkan ke favorit.')
                ->assertJsonPath('data.id', $book->id);
            $this->assertDatabaseHas('favorites', ['user_id' => $user->id, 'book_id' => $book->id]);
        }
        $this->getJson('/api/favorites')->assertOk()
            ->assertJsonCount(3, 'data')
            ->assertJsonPath('data.0.id', $books[0]->id)
            ->assertJsonStructure(['data' => [['id', 'title', 'author', 'isbn',
                'publisher', 'year', 'description', 'created_at', 'updated_at']]]);
    }

    public function test_new_user_has_an_empty_list(): void
    {
        $this->login();
        $this->getJson('/api/favorites')->assertOk()->assertExactJson(['data' => []]);
    }

    // AC3: duplicate response takes precedence over a full list.
    public function test_duplicate_is_409_even_when_list_is_full(): void
    {
        $user = $this->login();
        $books = $this->fillFavorites($user);
        $this->postJson('/api/favorites', ['book_id' => $books[0]->id])
            ->assertStatus(409)->assertExactJson(['message' => 'Buku sudah ada di favorit.']);
        $this->assertDatabaseCount('favorites', 3);
    }

    public function test_duplicate_is_409_when_slots_remain(): void
    {
        $this->login();
        $book = Book::factory()->create();
        $this->postJson('/api/favorites', ['book_id' => $book->id])->assertCreated();
        $this->postJson('/api/favorites', ['book_id' => $book->id])
            ->assertStatus(409)->assertJsonPath('message', 'Buku sudah ada di favorit.');
        $this->assertDatabaseCount('favorites', 1);
    }

    // AC4: all endpoints require authentication, not only the list.
    public function test_all_favorite_endpoints_require_a_token(): void
    {
        $book = Book::factory()->create();
        $this->getJson('/api/favorites')->assertUnauthorized();
        $this->postJson('/api/favorites', ['book_id' => $book->id])->assertUnauthorized();
        $this->deleteJson('/api/favorites/'.$book->id)->assertUnauthorized();
    }

    public function test_user_cannot_read_or_remove_another_users_favorites(): void
    {
        $owner = User::factory()->create();
        $books = $this->fillFavorites($owner);
        $this->login();
        $this->getJson('/api/favorites')->assertOk()->assertExactJson(['data' => []]);
        $this->deleteJson('/api/favorites/'.$books[0]->id)->assertNoContent();
        $this->assertDatabaseCount('favorites', 3);
        $this->assertDatabaseHas('favorites', ['user_id' => $owner->id, 'book_id' => $books[0]->id]);
        // Another user's full list must not consume the current user's quota.
        $this->postJson('/api/favorites', ['book_id' => $books[0]->id])->assertCreated();
    }

    public function test_client_cannot_choose_owner_or_slot(): void
    {
        $user = $this->login();
        $other = User::factory()->create();
        $book = Book::factory()->create();
        $this->postJson('/api/favorites', [
            'book_id' => $book->id, 'user_id' => $other->id, 'slot' => '4',
        ])->assertCreated();
        $this->assertDatabaseHas('favorites', ['user_id' => $user->id, 'book_id' => $book->id, 'slot' => '1']);
        $this->assertDatabaseMissing('favorites', ['user_id' => $other->id]);
    }

    // AC5: invalid inputs leave storage untouched.
    public function test_invalid_book_ids_return_validation_errors(): void
    {
        $this->login();
        foreach ([[], ['book_id' => 'abc'], ['book_id' => 1.5], ['book_id' => -1], ['book_id' => 999999]] as $body) {
            $this->postJson('/api/favorites', $body)
                ->assertUnprocessable()->assertJsonValidationErrors('book_id');
        }
        $this->assertDatabaseCount('favorites', 0);
    }

    // AC6: delete is repeatable and frees the slot for a different book.
    public function test_removing_favorite_frees_capacity_and_is_idempotent(): void
    {
        $user = $this->login();
        $books = $this->fillFavorites($user);
        $replacement = Book::factory()->create();
        $this->deleteJson('/api/favorites/'.$books[0]->id)->assertNoContent();
        $this->deleteJson('/api/favorites/'.$books[0]->id)->assertNoContent();
        $this->assertDatabaseCount('favorites', 2);
        $this->assertDatabaseHas('books', ['id' => $books[0]->id]);
        $this->postJson('/api/favorites', ['book_id' => $replacement->id])->assertCreated();
        $this->getJson('/api/favorites')->assertOk()->assertJsonCount(3, 'data');
        $this->assertDatabaseMissing('favorites', ['user_id' => $user->id, 'book_id' => $books[0]->id]);
    }

    public function test_removing_a_nonexistent_book_returns_404(): void
    {
        $this->login();
        $this->deleteJson('/api/favorites/999999')->assertNotFound();
    }
}
