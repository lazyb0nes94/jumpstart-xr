using UnityEditor;

namespace JumpStart.Editor
{
    /// <summary>
    /// Import defaults for the models the Blender scripts (art/blender) write to Assets/Art/Models.
    /// Applied only on a model's first import, so changes made later in the Inspector are kept.
    /// </summary>
    public class ArtModelImportDefaults : AssetPostprocessor
    {
        const string Folder = "Assets/Art/Models/";

        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith(Folder) || !assetImporter.importSettingsMissing)
                return;

            var importer = (ModelImporter)assetImporter;
            // The scripts export with Blender's standard axes (baking them in Blender breaks child
            // empties), so Unity does the axis conversion.
            importer.bakeAxisConversion = true;
            // Props are moved by transforms; the files carry no animation, cameras or lights.
            importer.importAnimation = false;
            importer.animationType = ModelImporterAnimationType.None;
            importer.importCameras = false;
            importer.importLights = false;
        }
    }
}
