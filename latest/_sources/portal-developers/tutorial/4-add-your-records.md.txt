# Add your records

Every sample belongs to a dataset, and every dataset to a project. You add one of each in the portal's administration interface, then a rock sample and its density measurement.

## Create your account

1. Create an account that can change everything in the portal.

   ```bash
   docker compose run --rm django python manage.py createsuperuser
   ```

2. Enter your email address when asked, then a password, then the same password again.

The command ends with `Superuser created successfully.`

## Sign in

Open <http://localhost:8000/admin/> and sign in with your email address and password.

The page is headed **Portal Administration**. It has a group headed **ROCKS** that lists **Density Measurements** and **Rock Samples**, the two types you registered.

## Add a project and dataset

1. In the **PROJECT** group, select **Add** beside **Projects**.
2. In **Name**, type `Rock study`.
3. Select the **Access & Visibility** heading to open it, and set **Visibility** to **Public**. Select **Save**. The list of projects opens and shows **Rock study**, with **Public** in the **Visibility** column.
4. In the **DATASET** group, select **Add** beside **Datasets**.
5. In **Name**, type `Granite survey`. In **Project**, choose **Rock study**.
6. Set **Visibility** to **Public** and tick **Published**. Select **Save**.

The list of datasets opens and shows **Granite survey**. Anyone may see a sample or measurement only when its dataset is public and published and its project is public, and [how a portal decides who sees a record](../../users/explanation/record-access.md) explains why.

## Add the sample

1. In the **ROCKS** group, select **Add** beside **Rock Samples**.
2. In **Name**, type `Granite G-1`. In **Dataset**, choose **Granite survey**.
3. In **Rock type**, type `Igneous`. In **Collection date**, type `2026-10-01`. In **Weight grams**, type `512.5`.
4. Select **Save**.

The list of samples opens. It shows **Granite G-1**, with **Rock Sample** in the **Sample type** column.

## Add the measurement

1. In the **ROCKS** group, select **Add** beside **Density Measurements**.
2. In **Name**, type `Bulk density`. In **Sample**, choose **Granite G-1**. In **Dataset**, choose **Granite survey**.
3. In **Value**, type `2.65`. In the **Uncertainty** just below **Value**, type `0.05`. In **Method**, type `Archimedes`.
4. Select **Save**.

The list of measurements opens. It shows **Bulk density** on the sample **Granite G-1**, with **Density Measurement** in the **Measurement type** column.
