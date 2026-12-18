/*
 * Small bits of behaviour for the site. Uses jQuery, which is loaded first.
 * (Slideshows, product tabs and the mobile menu are handled by Bootstrap's
 * own JavaScript, through the data-ride / data-toggle attributes in the HTML.)
 */
$(function () {
  // Homepage "Featured Products": the page contains every product; show a
  // random selection of them on each visit. The number comes from
  // params.featuredProducts in hugo.toml.
  var $column = $('.featured-products');
  if ($column.length) {
    var count = parseInt($column.data('featured-count'), 10) || 5;
    var tiles = $column.find('.featured-product').get();
    // Fisher-Yates shuffle
    for (var i = tiles.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = tiles[i]; tiles[i] = tiles[j]; tiles[j] = t;
    }
    $(tiles).each(function (index, tile) {
      tile.hidden = index >= count;
      $column.append(tile);
    });
  }
});
