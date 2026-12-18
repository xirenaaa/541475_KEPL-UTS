<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('favorites', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();
            $table->foreignId('book_id')->constrained()->cascadeOnDelete();
            // Three unique slots enforce the per-user limit in the database too.
            $table->enum('slot', ['1', '2', '3']);
            $table->unique(['user_id', 'book_id']);
            $table->unique(['user_id', 'slot']);
            $table->index('book_id');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('favorites');
    }
};
