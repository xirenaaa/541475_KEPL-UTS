<?php

namespace App\Http\Controllers;

use App\Models\Book;
use App\Models\User;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

class FavoriteController extends Controller
{
    public function index(Request $request)
    {
        $bookIds = DB::table('favorites')
            ->where('user_id', $request->user()->id)
            ->select('book_id');

        return response()->json([
            'data' => Book::whereIn('id', $bookIds)->orderBy('id')->get(),
        ]);
    }

    public function store(Request $request)
    {
        $validated = $request->validate([
            'book_id' => ['required', 'integer', 'min:1', 'exists:books,id'],
        ]);

        return DB::transaction(function () use ($request, $validated) {
            $userId = $request->user()->id;
            // Lock an existing parent row, including when the favorite list is empty.
            User::whereKey($userId)->lockForUpdate()->firstOrFail();
            // Keep the book alive until insertion, alongside its foreign key guard.
            $book = Book::whereKey($validated['book_id'])->sharedLock()->first();
            if (! $book) {
                return response()->json([
                    'message' => 'Buku tidak ditemukan.',
                    'errors' => ['book_id' => ['Buku tidak ditemukan.']],
                ], 422);
            }

            $favorites = DB::table('favorites')->where('user_id', $userId)->get();
            if ($favorites->contains('book_id', $book->id)) {
                return response()->json(['message' => 'Buku sudah ada di favorit.'], 409);
            }

            $slot = collect(['1', '2', '3'])->diff($favorites->pluck('slot'))->first();
            if ($slot === null) {
                $message = 'Maksimal 3 buku favorit per pengguna.';

                return response()->json([
                    'message' => $message,
                    'errors' => ['book_id' => [$message]],
                ], 422);
            }

            DB::table('favorites')->insert([
                'user_id' => $userId,
                'book_id' => $book->id,
                'slot' => $slot,
            ]);

            return response()->json([
                'message' => 'Buku ditambahkan ke favorit.',
                'data' => $book,
            ], 201);
        }, 3);
    }

    public function destroy(Request $request, Book $book)
    {
        DB::transaction(function () use ($request, $book) {
            $userId = $request->user()->id;
            User::whereKey($userId)->lockForUpdate()->firstOrFail();
            DB::table('favorites')->where('user_id', $userId)
                ->where('book_id', $book->id)->delete();
        }, 3);

        return response()->noContent();
    }
}
