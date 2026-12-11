/*
    build a srcset from a DaSCH IIIF thumbnail URL (size !300,300)
    sizes use "^!N,N": the server answers 400 for "!N,N" when the original is smaller
    return an empty string for other URLs (PDF thumbnails, icons, placeholders)
*/
function iiifSrcset(url) {
  var marker = "/full/!300,300/";
  if (
    !url ||
    url.indexOf("iiif.dasch.swiss") === -1 ||
    url.indexOf(marker) === -1
  ) {
    return "";
  }
  return [400, 800, 1200]
    .map(function (size) {
      return (
        url.replace(marker, "/full/^!" + size + "," + size + "/") +
        " " +
        size +
        "w"
      );
    })
    .join(", ");
}
